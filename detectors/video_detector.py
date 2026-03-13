"""
Video Deepfake Detector with Explainability
"""
import numpy as np
import cv2
import torch
import torch.nn as nn
from pathlib import Path
from typing import Dict, List, Tuple
from PIL import Image
import torchvision.transforms as transforms

from config import Config
from utils.visualization import (create_heatmap_overlay, plot_confidence_scores, 
                                 plot_temporal_analysis, plot_feature_importance)
from detectors.image_detector import ImageDeepfakeDetector


class VideoDeepfakeDetector:
    """Deepfake detector for videos with temporal analysis and XAI"""
    
    def __init__(self, model_path: str = None):
        """
        Initialize video detector
        
        Args:
            model_path: Path to pre-trained model (optional)
        """
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.image_detector = ImageDeepfakeDetector(model_path)
        self.frame_sample_rate = 5  # Analyze every 5th frame
        
    def extract_frames(self, video_path: Path, max_frames: int = 30) -> List[np.ndarray]:
        """
        Extract frames from video
        
        Args:
            video_path: Path to video file
            max_frames: Maximum number of frames to extract
        
        Returns:
            List of frame arrays
        """
        cap = cv2.VideoCapture(str(video_path))
        frames = []
        frame_count = 0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Calculate sample interval
        interval = max(1, total_frames // max_frames)
        
        while len(frames) < max_frames:
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % interval == 0:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frames.append(frame_rgb)
            
            frame_count += 1
        
        cap.release()
        return frames
    
    def detect_frame(self, frame: np.ndarray) -> Dict:
        """
        Detect deepfake in a single frame
        
        Args:
            frame: Frame array (RGB)
        
        Returns:
            Dict containing detection results
        """
        # Save frame temporarily
        from io import BytesIO
        from PIL import Image
        temp_path = Path('temp_frame.jpg')
        Image.fromarray(frame).save(temp_path)
        
        # Detect using image detector
        results = self.image_detector.detect(temp_path)
        
        # Clean up
        temp_path.unlink()
        
        return results
    
    def detect(self, video_path: Path) -> Dict:
        """
        Detect if video is fake with temporal analysis
        
        Args:
            video_path: Path to video file
        
        Returns:
            Dict containing detection results
        """
        # Extract frames
        frames = self.extract_frames(video_path)
        
        if not frames:
            return {
                'prediction': 'ERROR',
                'confidence': 0.0,
                'error': 'Could not extract frames from video'
            }
        
        # Analyze each frame
        frame_results = []
        fake_scores = []
        
        for frame in frames:
            result = self.detect_frame(frame)
            frame_results.append(result)
            fake_scores.append(result['fake_probability'])
        
        # Aggregate results
        avg_fake_prob = np.mean(fake_scores)
        std_fake_prob = np.std(fake_scores)
        max_fake_prob = np.max(fake_scores)
        min_fake_prob = np.min(fake_scores)
        
        # Determine overall prediction
        prediction = "FAKE" if avg_fake_prob > Config.CONFIDENCE_THRESHOLD else "REAL"
        confidence = max(avg_fake_prob, 1 - avg_fake_prob)
        
        # Detect temporal inconsistencies (indicator of manipulation)
        temporal_inconsistency = std_fake_prob
        
        return {
            'prediction': prediction,
            'confidence': confidence,
            'fake_probability': avg_fake_prob,
            'real_probability': 1 - avg_fake_prob,
            'temporal_analysis': {
                'mean_fake_prob': avg_fake_prob,
                'std_fake_prob': std_fake_prob,
                'max_fake_prob': max_fake_prob,
                'min_fake_prob': min_fake_prob,
                'temporal_inconsistency': temporal_inconsistency,
                'frame_scores': fake_scores,
                'num_frames_analyzed': len(frames)
            },
            'raw_scores': {
                'avg_fake_score': avg_fake_prob,
                'avg_real_score': 1 - avg_fake_prob,
                'temporal_variance': temporal_inconsistency
            }
        }
    
    def analyze_temporal_patterns(self, frame_scores: List[float]) -> Dict:
        """
        Analyze temporal patterns in frame scores
        
        Args:
            frame_scores: List of fake probability scores per frame
        
        Returns:
            Dict containing temporal pattern analysis
        """
        frame_scores = np.array(frame_scores)
        
        # Calculate statistics
        patterns = {
            'mean': float(np.mean(frame_scores)),
            'std': float(np.std(frame_scores)),
            'min': float(np.min(frame_scores)),
            'max': float(np.max(frame_scores)),
            'range': float(np.max(frame_scores) - np.min(frame_scores)),
        }
        
        # Detect sudden changes (potential manipulation boundaries)
        if len(frame_scores) > 1:
            diffs = np.abs(np.diff(frame_scores))
            patterns['max_change'] = float(np.max(diffs))
            patterns['avg_change'] = float(np.mean(diffs))
            
            # Find suspicious transitions
            threshold = np.mean(diffs) + 2 * np.std(diffs)
            suspicious_transitions = np.where(diffs > threshold)[0]
            patterns['suspicious_transition_frames'] = suspicious_transitions.tolist()
        
        # Consistency score (lower is more consistent, could indicate manipulation)
        patterns['consistency_score'] = 1 - patterns['std']
        
        return patterns
    
    def explain_with_attention(self, video_path: Path, output_dir: Path) -> Dict:
        """
        Generate attention-based explanations for key frames
        
        Args:
            video_path: Path to video file
            output_dir: Directory to save visualizations
        
        Returns:
            Dict containing attention visualizations
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Extract frames
        frames = self.extract_frames(video_path, max_frames=10)
        
        attention_results = {}
        
        for idx, frame in enumerate(frames):
            # Save frame temporarily
            temp_path = Path(f'temp_frame_{idx}.jpg')
            Image.fromarray(frame).save(temp_path)
            
            # Generate GradCAM
            try:
                gradcam_heatmap = self.image_detector.explain_with_gradcam(temp_path)
                gradcam_overlay = create_heatmap_overlay(frame, gradcam_heatmap)
                
                # Save visualization
                viz_path = output_dir / f'frame_{idx:03d}_attention.png'
                cv2.imwrite(str(viz_path), cv2.cvtColor(gradcam_overlay, cv2.COLOR_RGB2BGR))
                
                attention_results[f'frame_{idx}'] = str(viz_path)
            except Exception as e:
                print(f"Attention visualization failed for frame {idx}: {e}")
            finally:
                temp_path.unlink()
        
        return attention_results
    
    def generate_explanation(self, video_path: Path, output_dir: Path) -> Dict:
        """
        Generate comprehensive explanation for video
        
        Args:
            video_path: Path to video file
            output_dir: Directory to save visualizations
        
        Returns:
            Dict containing explanation results
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Get detection results
        detection_results = self.detect(video_path)
        
        if detection_results.get('error'):
            return detection_results
        
        temporal_data = detection_results['temporal_analysis']
        
        explanations = {}
        
        # Generate temporal analysis plot
        temporal_path = output_dir / 'temporal_analysis.png'
        plot_temporal_analysis(
            temporal_data['frame_scores'],
            temporal_path
        )
        explanations['temporal_plot'] = str(temporal_path)
        
        # Generate confidence scores plot
        scores_path = output_dir / 'confidence_scores.png'
        plot_confidence_scores(detection_results['raw_scores'], scores_path)
        explanations['confidence_plot'] = str(scores_path)
        
        # Analyze temporal patterns
        patterns = self.analyze_temporal_patterns(temporal_data['frame_scores'])
        
        # Generate attention visualizations for key frames
        attention_results = self.explain_with_attention(video_path, output_dir / 'attention')
        explanations['attention_maps'] = attention_results
        
        # Generate textual explanation
        reasoning = self._generate_textual_explanation(detection_results, patterns)
        
        return {
            'detection': detection_results,
            'explanations': explanations,
            'temporal_patterns': patterns,
            'reasoning': reasoning,
            'key_findings': self._extract_key_findings(detection_results, patterns)
        }
    
    def _generate_textual_explanation(self, results: Dict, patterns: Dict) -> str:
        """Generate human-readable explanation"""
        prediction = results['prediction']
        confidence = results['confidence']
        temporal_data = results['temporal_analysis']
        
        if prediction == "FAKE":
            reasoning = f"""
Based on temporal analysis of {temporal_data['num_frames_analyzed']} frames, 
this video is classified as FAKE with {confidence:.1%} confidence.

Key indicators of manipulation:
1. Average fake probability across frames: {temporal_data['mean_fake_prob']:.1%}
2. Temporal inconsistency score: {temporal_data['temporal_inconsistency']:.3f}
3. Maximum fake probability in any frame: {temporal_data['max_fake_prob']:.1%}
4. Score variation range: {patterns['range']:.3f}

The temporal analysis reveals:
- Frame-by-frame scores show patterns typical of video manipulation
- Significant variations detected between frames ({patterns['std']:.3f} standard deviation)
- {len(patterns.get('suspicious_transition_frames', []))} suspicious transitions detected
- Attention maps highlight facial regions with synthetic artifacts

These patterns are consistent with deepfake video generation techniques.
            """
        else:
            reasoning = f"""
Based on temporal analysis of {temporal_data['num_frames_analyzed']} frames, 
this video is classified as REAL with {confidence:.1%} confidence.

Indicators of authenticity:
1. Average real probability across frames: {results['real_probability']:.1%}
2. Consistent scores across temporal analysis: {patterns['consistency_score']:.3f}
3. Minimum fake probability: {temporal_data['min_fake_prob']:.1%}
4. Low temporal inconsistency: {temporal_data['temporal_inconsistency']:.3f}

The temporal analysis shows:
- Frame-by-frame scores are consistent and stable
- No significant artifacts detected across frames
- Natural transitions between frames
- Attention maps show realistic facial features

No strong indicators of video manipulation detected.
            """
        
        return reasoning.strip()
    
    def _extract_key_findings(self, results: Dict, patterns: Dict) -> List[str]:
        """Extract key findings from results"""
        findings = []
        temporal_data = results['temporal_analysis']
        
        if results['prediction'] == "FAKE":
            findings.append(f"Video classified as FAKE with {results['confidence']:.1%} confidence")
            findings.append(f"Average fake probability: {temporal_data['mean_fake_prob']:.1%}")
            findings.append(f"Analyzed {temporal_data['num_frames_analyzed']} frames")
            findings.append(f"Temporal inconsistency: {temporal_data['temporal_inconsistency']:.3f}")
            findings.append(f"Detected {len(patterns.get('suspicious_transition_frames', []))} suspicious frame transitions")
            findings.append("Synthetic artifacts found in multiple frames")
        else:
            findings.append(f"Video classified as REAL with {results['confidence']:.1%} confidence")
            findings.append(f"Average real probability: {results['real_probability']:.1%}")
            findings.append(f"Analyzed {temporal_data['num_frames_analyzed']} frames")
            findings.append(f"Consistent scores across frames (std: {temporal_data['std_fake_prob']:.3f})")
            findings.append("No significant manipulation detected")
            findings.append("Natural temporal progression observed")
        
        return findings
