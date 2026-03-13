"""
Gradio Web Interface for Deepfake Detection
"""
import gradio as gr
import json
from pathlib import Path
from PIL import Image

from config import Config
from detectors.image_detector import ImageDeepfakeDetector
from detectors.video_detector import VideoDeepfakeDetector
from detectors.audio_detector import AudioDeepfakeDetector


# Initialize detectors
print("Loading detectors...")
Config.create_directories()
image_detector = ImageDeepfakeDetector()
video_detector = VideoDeepfakeDetector()
audio_detector = AudioDeepfakeDetector()
print("Detectors loaded!")


def detect_image(image_file):
    """Process uploaded image"""
    if image_file is None:
        return "Please upload an image", None, None, None
    
    try:
        # Save temporarily
        temp_path = Path('temp_image.jpg')
        Image.fromarray(image_file).save(temp_path)
        
        # Create output directory
        output_dir = Config.RESULTS_FOLDER / 'gradio_temp'
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Analyze
        results = image_detector.generate_explanation(temp_path, output_dir)
        
        # Clean up
        temp_path.unlink()
        
        # Prepare outputs
        prediction = results['detection']['prediction']
        confidence = results['detection']['confidence']
        
        summary_text = f"""
## Detection Result: {prediction}
**Confidence:** {confidence:.1%}

### Key Findings:
{chr(10).join([f"- {finding}" for finding in results['key_findings']])}

### Detailed Explanation:
{results['reasoning']}
        """
        
        # Load visualizations
        gradcam_img = None
        lime_img = None
        confidence_img = None
        
        if 'gradcam' in results['explanations']:
            gradcam_img = str(results['explanations']['gradcam'])
        
        if 'lime' in results['explanations']:
            lime_img = str(results['explanations']['lime'])
        
        if 'confidence_plot' in results['explanations']:
            confidence_img = str(results['explanations']['confidence_plot'])
        
        return summary_text, gradcam_img, lime_img, confidence_img
    
    except Exception as e:
        return f"Error: {str(e)}", None, None, None


def detect_video(video_file):
    """Process uploaded video"""
    if video_file is None:
        return "Please upload a video", None, None
    
    try:
        video_path = Path(video_file)
        
        # Create output directory
        output_dir = Config.RESULTS_FOLDER / 'gradio_temp_video'
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Analyze
        results = video_detector.generate_explanation(video_path, output_dir)
        
        # Prepare outputs
        prediction = results['detection']['prediction']
        confidence = results['detection']['confidence']
        temporal = results['detection']['temporal_analysis']
        
        summary_text = f"""
## Detection Result: {prediction}
**Confidence:** {confidence:.1%}

### Temporal Analysis:
- Frames Analyzed: {temporal['num_frames_analyzed']}
- Average Fake Probability: {temporal['mean_fake_prob']:.1%}
- Temporal Inconsistency: {temporal['temporal_inconsistency']:.3f}

### Key Findings:
{chr(10).join([f"- {finding}" for finding in results['key_findings']])}

### Detailed Explanation:
{results['reasoning']}
        """
        
        # Load visualizations
        temporal_img = None
        confidence_img = None
        
        if 'temporal_plot' in results['explanations']:
            temporal_img = str(results['explanations']['temporal_plot'])
        
        if 'confidence_plot' in results['explanations']:
            confidence_img = str(results['explanations']['confidence_plot'])
        
        return summary_text, temporal_img, confidence_img
    
    except Exception as e:
        return f"Error: {str(e)}", None, None


def detect_audio(audio_file):
    """Process uploaded audio"""
    if audio_file is None:
        return "Please upload an audio file", None, None
    
    try:
        audio_path = Path(audio_file)
        
        # Create output directory
        output_dir = Config.RESULTS_FOLDER / 'gradio_temp_audio'
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Analyze
        results = audio_detector.generate_explanation(audio_path, output_dir)
        
        # Prepare outputs
        prediction = results['detection']['prediction']
        confidence = results['detection']['confidence']
        
        summary_text = f"""
## Detection Result: {prediction}
**Confidence:** {confidence:.1%}

### Spectral Analysis:
- Phase Coherence: {results['artifacts']['phase_coherence']:.3f}
- Temporal Variance: {results['artifacts']['temporal_variance']:.3f}
- Abrupt Transitions: {results['artifacts']['abrupt_transitions']:.3f}

### Key Findings:
{chr(10).join([f"- {finding}" for finding in results['key_findings']])}

### Detailed Explanation:
{results['reasoning']}
        """
        
        # Load visualizations
        spectrogram_img = None
        confidence_img = None
        
        if 'spectrogram' in results['explanations']:
            spectrogram_img = str(results['explanations']['spectrogram'])
        
        if 'confidence_plot' in results['explanations']:
            confidence_img = str(results['explanations']['confidence_plot'])
        
        return summary_text, spectrogram_img, confidence_img
    
    except Exception as e:
        return f"Error: {str(e)}", None, None


# Create Gradio interface
with gr.Blocks(title="Deepfake Detection with XAI") as demo:
    gr.Markdown("""
    # 🔍 Interpretable Deepfake Detection Framework
    
    Upload an image, video, or audio file to detect if it's fake or real. 
    The system will not only provide the detection result but also **explain why** using advanced XAI techniques.
    
    **Supported Formats:**
    - **Images:** PNG, JPG, JPEG, GIF, BMP
    - **Videos:** MP4, AVI, MOV, MKV, WEBM
    - **Audio:** MP3, WAV, OGG, FLAC, M4A
    """)
    
    with gr.Tabs():
        # Image Detection Tab
        with gr.Tab("📷 Image Detection"):
            gr.Markdown("### Upload an image to analyze")
            
            with gr.Row():
                with gr.Column(scale=1):
                    image_input = gr.Image(label="Upload Image", type="numpy")
                    image_button = gr.Button("Analyze Image", variant="primary")
                
                with gr.Column(scale=1):
                    image_output = gr.Markdown(label="Analysis Results")
            
            gr.Markdown("### Explainability Visualizations")
            with gr.Row():
                gradcam_output = gr.Image(label="GradCAM Heatmap")
                lime_output = gr.Image(label="LIME Explanation")
                image_confidence_output = gr.Image(label="Confidence Scores")
            
            image_button.click(
                fn=detect_image,
                inputs=image_input,
                outputs=[image_output, gradcam_output, lime_output, image_confidence_output]
            )
        
        # Video Detection Tab
        with gr.Tab("🎥 Video Detection"):
            gr.Markdown("### Upload a video to analyze")
            
            with gr.Row():
                with gr.Column(scale=1):
                    video_input = gr.Video(label="Upload Video")
                    video_button = gr.Button("Analyze Video", variant="primary")
                
                with gr.Column(scale=1):
                    video_output = gr.Markdown(label="Analysis Results")
            
            gr.Markdown("### Temporal Analysis Visualizations")
            with gr.Row():
                temporal_output = gr.Image(label="Temporal Analysis")
                video_confidence_output = gr.Image(label="Confidence Scores")
            
            video_button.click(
                fn=detect_video,
                inputs=video_input,
                outputs=[video_output, temporal_output, video_confidence_output]
            )
        
        # Audio Detection Tab
        with gr.Tab("🎵 Audio Detection"):
            gr.Markdown("### Upload an audio file to analyze")
            
            with gr.Row():
                with gr.Column(scale=1):
                    audio_input = gr.Audio(label="Upload Audio", type="filepath")
                    audio_button = gr.Button("Analyze Audio", variant="primary")
                
                with gr.Column(scale=1):
                    audio_output = gr.Markdown(label="Analysis Results")
            
            gr.Markdown("### Spectral Analysis Visualizations")
            with gr.Row():
                spectrogram_output = gr.Image(label="Spectrogram Analysis")
                audio_confidence_output = gr.Image(label="Confidence Scores")
            
            audio_button.click(
                fn=detect_audio,
                inputs=audio_input,
                outputs=[audio_output, spectrogram_output, audio_confidence_output]
            )
    
    gr.Markdown("""
    ---
    ### About
    
    This framework uses **Explainable AI (XAI)** techniques to provide transparent deepfake detection:
    
    - **GradCAM:** Shows which regions of the image the model focuses on
    - **LIME:** Highlights specific features that contribute to the decision
    - **Temporal Analysis:** For videos, tracks consistency across frames
    - **Spectral Analysis:** For audio, analyzes frequency patterns and artifacts
    
    The explanations help you understand **why** the content was classified as fake or real,
    making the detection process transparent and trustworthy.
    """)


if __name__ == "__main__":
    print("Launching Gradio Interface...")
    print("Open your browser at: http://localhost:7860")
    demo.launch(server_name="127.0.0.1", server_port=7860, share=False)
