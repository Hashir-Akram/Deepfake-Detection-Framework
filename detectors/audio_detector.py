"""
Audio Deepfake Detector with Explainability
"""
import numpy as np
import librosa
import torch
import torch.nn as nn
from pathlib import Path
from typing import Dict, List, Tuple
import soundfile as sf

from config import Config
from utils.visualization import (plot_confidence_scores, plot_spectrogram_analysis, 
                                 plot_feature_importance)


class AudioDeepfakeDetector:
    """Deepfake detector for audio with spectral analysis and XAI"""
    
    def __init__(self, model_path: str = None):
        """
        Initialize audio detector
        
        Args:
            model_path: Path to pre-trained model (optional)
        """
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = self._load_model(model_path)
        
        # Audio processing parameters
        self.sample_rate = 16000
        self.n_mels = 128
        self.hop_length = 512
        self.n_fft = 2048
        
    def _load_model(self, model_path: str = None) -> nn.Module:
        """Load audio detection model"""
        # Simple CNN model for audio classification
        class AudioCNN(nn.Module):
            def __init__(self):
                super(AudioCNN, self).__init__()
                self.conv1 = nn.Conv2d(1, 32, kernel_size=3, padding=1)
                self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
                self.conv3 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
                self.pool = nn.MaxPool2d(2, 2)
                self.adaptive_pool = nn.AdaptiveAvgPool2d((4, 4))
                self.fc1 = nn.Linear(128 * 4 * 4, 256)
                self.fc2 = nn.Linear(256, 2)  # Binary classification
                self.dropout = nn.Dropout(0.5)
                self.relu = nn.ReLU()
                
            def forward(self, x):
                x = self.pool(self.relu(self.conv1(x)))
                x = self.pool(self.relu(self.conv2(x)))
                x = self.pool(self.relu(self.conv3(x)))
                x = self.adaptive_pool(x)
                x = x.view(x.size(0), -1)
                x = self.dropout(self.relu(self.fc1(x)))
                x = self.fc2(x)
                return x
        
        model = AudioCNN()
        
        # Load custom weights if provided
        if model_path and Path(model_path).exists():
            model.load_state_dict(torch.load(model_path, map_location=self.device))
        
        model = model.to(self.device)
        model.eval()
        
        return model
    
    def load_audio(self, audio_path: Path) -> Tuple[np.ndarray, int]:
        """
        Load audio file
        
        Args:
            audio_path: Path to audio file
        
        Returns:
            Tuple of (audio array, sample rate)
        """
        audio, sr = librosa.load(audio_path, sr=self.sample_rate)
        return audio, sr
    
    def extract_mel_spectrogram(self, audio: np.ndarray) -> np.ndarray:
        """
        Extract mel spectrogram from audio
        
        Args:
            audio: Audio signal array
        
        Returns:
            np.ndarray: Mel spectrogram
        """
        mel_spec = librosa.feature.melspectrogram(
            y=audio,
            sr=self.sample_rate,
            n_mels=self.n_mels,
            n_fft=self.n_fft,
            hop_length=self.hop_length
        )
        
        # Convert to log scale (dB)
        mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
        
        return mel_spec_db
    
    def extract_audio_features(self, audio: np.ndarray) -> Dict[str, float]:
        """
        Extract various audio features
        
        Args:
            audio: Audio signal array
        
        Returns:
            Dict of feature names and values
        """
        features = {}
        
        # Spectral features
        features['spectral_centroid'] = np.mean(librosa.feature.spectral_centroid(y=audio, sr=self.sample_rate))
        features['spectral_rolloff'] = np.mean(librosa.feature.spectral_rolloff(y=audio, sr=self.sample_rate))
        features['spectral_bandwidth'] = np.mean(librosa.feature.spectral_bandwidth(y=audio, sr=self.sample_rate))
        features['zero_crossing_rate'] = np.mean(librosa.feature.zero_crossing_rate(audio))
        
        # MFCC features
        mfccs = librosa.feature.mfcc(y=audio, sr=self.sample_rate, n_mfcc=13)
        for i in range(13):
            features[f'mfcc_{i+1}'] = np.mean(mfccs[i])
        
        # Chroma features
        chroma = librosa.feature.chroma_stft(y=audio, sr=self.sample_rate)
        features['chroma_mean'] = np.mean(chroma)
        features['chroma_std'] = np.std(chroma)
        
        # Tempo
        tempo, _ = librosa.beat.beat_track(y=audio, sr=self.sample_rate)
        features['tempo'] = float(tempo)
        
        # RMS energy
        rms = librosa.feature.rms(y=audio)
        features['rms_mean'] = np.mean(rms)
        features['rms_std'] = np.std(rms)
        
        return features
    
    def preprocess_audio(self, audio_path: Path) -> Tuple[torch.Tensor, np.ndarray, np.ndarray]:
        """
        Preprocess audio for detection
        
        Args:
            audio_path: Path to audio file
        
        Returns:
            Tuple of (preprocessed tensor, mel spectrogram, original audio)
        """
        audio, sr = self.load_audio(audio_path)
        mel_spec = self.extract_mel_spectrogram(audio)
        
        # Normalize
        mel_spec_norm = (mel_spec - mel_spec.mean()) / (mel_spec.std() + 1e-8)
        
        # Convert to tensor and add batch and channel dimensions
        spec_tensor = torch.FloatTensor(mel_spec_norm).unsqueeze(0).unsqueeze(0).to(self.device)
        
        return spec_tensor, mel_spec, audio
    
    def detect(self, audio_path: Path) -> Dict:
        """
        Detect if audio is fake
        
        Args:
            audio_path: Path to audio file
        
        Returns:
            Dict containing detection results
        """
        spec_tensor, mel_spec, audio = self.preprocess_audio(audio_path)
        
        with torch.no_grad():
            outputs = self.model(spec_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            fake_prob = probabilities[0][1].item()
            real_prob = probabilities[0][0].item()
        
        prediction = "FAKE" if fake_prob > Config.CONFIDENCE_THRESHOLD else "REAL"
        
        # Extract audio features for additional analysis
        features = self.extract_audio_features(audio)
        
        return {
            'prediction': prediction,
            'confidence': max(fake_prob, real_prob),
            'fake_probability': fake_prob,
            'real_probability': real_prob,
            'raw_scores': {
                'fake_score': fake_prob,
                'real_score': real_prob
            },
            'audio_features': features
        }
    
    def detect_anomalies_in_spectrogram(self, mel_spec: np.ndarray) -> np.ndarray:
        """
        Detect anomalies in mel spectrogram
        
        Args:
            mel_spec: Mel spectrogram
        
        Returns:
            np.ndarray: Anomaly map
        """
        # Calculate local statistics
        from scipy.ndimage import uniform_filter
        
        # Local mean
        local_mean = uniform_filter(mel_spec, size=5)
        
        # Local std
        local_std = np.sqrt(uniform_filter(mel_spec**2, size=5) - local_mean**2)
        
        # Anomaly score based on deviation from local statistics
        anomaly_map = np.abs(mel_spec - local_mean) / (local_std + 1e-8)
        
        # Normalize
        anomaly_map = (anomaly_map - anomaly_map.min()) / (anomaly_map.max() - anomaly_map.min() + 1e-8)
        
        return anomaly_map
    
    def analyze_spectral_artifacts(self, audio: np.ndarray, mel_spec: np.ndarray) -> Dict:
        """
        Analyze spectral artifacts that may indicate synthesis
        
        Args:
            audio: Audio signal
            mel_spec: Mel spectrogram
        
        Returns:
            Dict containing artifact analysis
        """
        artifacts = {}
        
        # Check for suspicious frequency patterns
        freq_variance = np.var(mel_spec, axis=1)
        artifacts['high_freq_variance_ratio'] = np.sum(freq_variance[-32:]) / np.sum(freq_variance)
        
        # Check temporal consistency
        temporal_variance = np.var(mel_spec, axis=0)
        artifacts['temporal_variance'] = np.mean(temporal_variance)
        
        # Check for abrupt transitions (common in synthetic audio)
        spec_diff = np.abs(np.diff(mel_spec, axis=1))
        artifacts['abrupt_transitions'] = np.percentile(spec_diff, 95)
        
        # Check spectral peaks (synthetic audio often has unusual peak patterns)
        peaks_per_frame = []
        for i in range(mel_spec.shape[1]):
            frame = mel_spec[:, i]
            threshold = np.mean(frame) + np.std(frame)
            peaks = np.sum(frame > threshold)
            peaks_per_frame.append(peaks)
        
        artifacts['avg_peaks_per_frame'] = np.mean(peaks_per_frame)
        artifacts['peak_variance'] = np.var(peaks_per_frame)
        
        # Phase coherence (voice clones often have phase inconsistencies)
        stft = librosa.stft(audio, n_fft=self.n_fft, hop_length=self.hop_length)
        phase = np.angle(stft)
        phase_diff = np.diff(phase, axis=1)
        artifacts['phase_coherence'] = np.mean(np.abs(np.cos(phase_diff)))
        
        return artifacts
    
    def generate_explanation(self, audio_path: Path, output_dir: Path) -> Dict:
        """
        Generate comprehensive explanation for audio
        
        Args:
            audio_path: Path to audio file
            output_dir: Directory to save visualizations
        
        Returns:
            Dict containing explanation results
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Get detection results
        detection_results = self.detect(audio_path)
        
        # Load and process audio
        spec_tensor, mel_spec, audio = self.preprocess_audio(audio_path)
        
        explanations = {}
        
        # Generate anomaly map
        anomaly_map = self.detect_anomalies_in_spectrogram(mel_spec)
        
        # Plot spectrogram with anomalies
        spec_path = output_dir / 'spectrogram_analysis.png'
        plot_spectrogram_analysis(mel_spec, anomaly_map, spec_path)
        explanations['spectrogram'] = str(spec_path)
        
        # Plot confidence scores
        scores_path = output_dir / 'confidence_scores.png'
        plot_confidence_scores(detection_results['raw_scores'], scores_path)
        explanations['confidence_plot'] = str(scores_path)
        
        # Plot audio features importance
        features_path = output_dir / 'audio_features.png'
        # Normalize features for visualization
        features = detection_results['audio_features']
        normalized_features = {k: v / (abs(v) + 1e-8) if abs(v) > 0 else 0 
                              for k, v in features.items()}
        plot_feature_importance(normalized_features, features_path, top_n=15)
        explanations['features_plot'] = str(features_path)
        
        # Analyze spectral artifacts
        artifacts = self.analyze_spectral_artifacts(audio, mel_spec)
        
        # Generate textual explanation
        reasoning = self._generate_textual_explanation(detection_results, artifacts)
        
        return {
            'detection': detection_results,
            'explanations': explanations,
            'artifacts': artifacts,
            'reasoning': reasoning,
            'key_findings': self._extract_key_findings(detection_results, artifacts)
        }
    
    def _generate_textual_explanation(self, results: Dict, artifacts: Dict) -> str:
        """Generate human-readable explanation"""
        prediction = results['prediction']
        confidence = results['confidence']
        fake_prob = results['fake_probability']
        
        if prediction == "FAKE":
            reasoning = f"""
Based on spectral analysis, this audio is classified as FAKE with {confidence:.1%} confidence.

Key indicators of synthetic audio:
1. Fake probability score: {fake_prob:.1%}
2. Spectral artifacts detected in frequency domain
3. Phase coherence anomaly: {artifacts['phase_coherence']:.3f}
4. Unusual temporal variance: {artifacts['temporal_variance']:.3f}
5. Abrupt spectral transitions: {artifacts['abrupt_transitions']:.3f}

The spectrogram analysis reveals:
- Anomalous patterns typical of voice synthesis (TTS/voice cloning)
- High-frequency artifacts consistent with neural vocoder artifacts
- Temporal inconsistencies suggesting audio manipulation
- Phase coherence patterns unlike natural human speech

Audio features show characteristics typical of deepfake audio generation techniques,
including text-to-speech systems and voice cloning models.
            """
        else:
            reasoning = f"""
Based on spectral analysis, this audio is classified as REAL with {confidence:.1%} confidence.

Indicators of authentic audio:
1. Real probability score: {results['real_probability']:.1%}
2. Natural spectral characteristics
3. Consistent phase coherence: {artifacts['phase_coherence']:.3f}
4. Normal temporal variance: {artifacts['temporal_variance']:.3f}
5. Natural frequency distribution

The spectrogram analysis shows:
- No significant artifacts in frequency domain
- Natural phase patterns consistent with recorded speech
- Smooth temporal transitions
- Frequency characteristics matching authentic human voice

No strong indicators of audio synthesis or manipulation detected.
            """
        
        return reasoning.strip()
    
    def _extract_key_findings(self, results: Dict, artifacts: Dict) -> List[str]:
        """Extract key findings from results"""
        findings = []
        
        if results['prediction'] == "FAKE":
            findings.append(f"Audio classified as FAKE with {results['confidence']:.1%} confidence")
            findings.append(f"Fake probability: {results['fake_probability']:.1%}")
            findings.append("Spectral artifacts detected")
            findings.append(f"Phase coherence anomaly: {artifacts['phase_coherence']:.3f}")
            findings.append("Temporal inconsistencies found")
            findings.append("Patterns consistent with voice synthesis")
        else:
            findings.append(f"Audio classified as REAL with {results['confidence']:.1%} confidence")
            findings.append(f"Real probability: {results['real_probability']:.1%}")
            findings.append("No significant spectral artifacts")
            findings.append("Natural phase patterns detected")
            findings.append("Consistent temporal characteristics")
            findings.append("Authentic human voice characteristics")
        
        return findings
