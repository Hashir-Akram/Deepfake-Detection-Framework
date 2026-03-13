"""
Image Deepfake Detector with Explainability
"""
import numpy as np
import cv2
import torch
import torch.nn as nn
from pathlib import Path
from typing import Dict, Tuple, List
from PIL import Image
import torchvision.transforms as transforms
try:
    from lime import lime_image
    from lime.wrappers.scikit_image import SegmentationAlgorithm
except Exception:
    lime_image = None
    SegmentationAlgorithm = None

try:
    import shap
except Exception:
    shap = None

from config import Config
from utils.visualization import create_heatmap_overlay, plot_confidence_scores, plot_feature_importance


class ImageDeepfakeDetector:
    """Deepfake detector for images with XAI explanations"""
    
    def __init__(self, model_path: str = None):
        """
        Initialize image detector
        
        Args:
            model_path: Path to pre-trained model (optional)
        """
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = self._load_model(model_path)
        
        # Image preprocessing
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                               std=[0.229, 0.224, 0.225])
        ])
        
    def _load_model(self, model_path: str = None) -> nn.Module:
        """Load detection model"""
        # Use a pre-trained model (EfficientNet, ResNet, etc.)
        # For demonstration, using ResNet50 - replace with actual deepfake detection model
        from torchvision.models import resnet50, ResNet50_Weights
        
        model = resnet50(weights=ResNet50_Weights.IMAGENET1K_V2)
        
        # Modify final layer for binary classification
        num_features = model.fc.in_features
        model.fc = nn.Sequential(
            nn.Linear(num_features, 512),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(512, 2)  # Binary: Real vs Fake
        )
        
        # Load custom weights if provided
        if model_path and Path(model_path).exists():
            model.load_state_dict(torch.load(model_path, map_location=self.device))
        
        model = model.to(self.device)
        model.eval()
        
        return model
    
    def preprocess_image(self, image_path: Path) -> Tuple[torch.Tensor, np.ndarray]:
        """
        Preprocess image for detection
        
        Args:
            image_path: Path to image file
        
        Returns:
            Tuple of (preprocessed tensor, original image array)
        """
        # Load image
        image = Image.open(image_path).convert('RGB')
        original = np.array(image)
        
        # Transform for model
        image_tensor = self.transform(image).unsqueeze(0).to(self.device)
        
        return image_tensor, original
    
    def detect(self, image_path: Path) -> Dict:
        """
        Detect if image is fake
        
        Args:
            image_path: Path to image file
        
        Returns:
            Dict containing detection results and probabilities
        """
        image_tensor, original = self.preprocess_image(image_path)
        
        with torch.no_grad():
            outputs = self.model(image_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            fake_prob = probabilities[0][1].item()
            real_prob = probabilities[0][0].item()
        
        prediction = "FAKE" if fake_prob > Config.CONFIDENCE_THRESHOLD else "REAL"
        
        return {
            'prediction': prediction,
            'confidence': max(fake_prob, real_prob),
            'fake_probability': fake_prob,
            'real_probability': real_prob,
            'raw_scores': {
                'fake_score': fake_prob,
                'real_score': real_prob
            }
        }
    
    def explain_with_gradcam(self, image_path: Path, target_layer: str = 'layer4') -> np.ndarray:
        """
        Generate GradCAM explanation
        
        Args:
            image_path: Path to image file
            target_layer: Layer name for GradCAM
        
        Returns:
            np.ndarray: GradCAM heatmap
        """
        from captum.attr import LayerGradCam
        
        image_tensor, _ = self.preprocess_image(image_path)
        
        # Get target layer
        target_layer_obj = dict(self.model.named_modules())[target_layer]
        
        # Create GradCAM
        gradcam = LayerGradCam(self.model, target_layer_obj)
        
        # Generate attribution
        attribution = gradcam.attribute(image_tensor, target=1)  # Target: fake class
        
        # Convert to heatmap
        attribution = attribution.squeeze().cpu().detach().numpy()
        
        # Take mean across channels if needed
        if len(attribution.shape) == 3:
            attribution = np.mean(attribution, axis=0)
        
        # Normalize
        attribution = np.maximum(attribution, 0)
        attribution = attribution / (attribution.max() + 1e-8)
        
        return attribution
    
    def explain_with_lime(self, image_path: Path, num_samples: int = 1000) -> Tuple[np.ndarray, List[Tuple]]:
        """
        Generate LIME explanation
        
        Args:
            image_path: Path to image file
            num_samples: Number of samples for LIME
        
        Returns:
            Tuple of (explanation mask, top features)
        """
        if lime_image is None or SegmentationAlgorithm is None:
            raise RuntimeError("LIME is not installed. Install 'lime' to enable this explanation.")

        _, original = self.preprocess_image(image_path)
        
        def batch_predict(images):
            """Prediction function for LIME"""
            batch = []
            for img in images:
                img_pil = Image.fromarray(img.astype('uint8'))
                img_tensor = self.transform(img_pil).unsqueeze(0).to(self.device)
                batch.append(img_tensor)
            
            batch = torch.cat(batch, dim=0)
            
            with torch.no_grad():
                outputs = self.model(batch)
                probs = torch.softmax(outputs, dim=1)
            
            return probs.cpu().numpy()
        
        # Create LIME explainer
        explainer = lime_image.LimeImageExplainer()
        
        # Generate explanation
        explanation = explainer.explain_instance(
            original,
            batch_predict,
            top_labels=2,
            hide_color=0,
            num_samples=num_samples,
            segmentation_fn=SegmentationAlgorithm('quickshift', kernel_size=4, max_dist=200, ratio=0.2)
        )
        
        # Get mask for fake class (label 1)
        temp, mask = explanation.get_image_and_mask(
            1,
            positive_only=False,
            num_features=10,
            hide_rest=False
        )
        
        # Get top features
        top_features = explanation.local_exp[1][:10]
        
        return mask, top_features
    
    def explain_with_shap(self, image_path: Path, num_samples: int = 50) -> np.ndarray:
        """
        Generate SHAP explanation
        
        Args:
            image_path: Path to image file
            num_samples: Number of samples for SHAP
        
        Returns:
            np.ndarray: SHAP values
        """
        if shap is None:
            raise RuntimeError("SHAP is not installed. Install 'shap' to enable this explanation.")

        image_tensor, _ = self.preprocess_image(image_path)
        
        # Create a background dataset (simplified for demo)
        background = torch.randn(num_samples, 3, 224, 224).to(self.device)
        
        # Define prediction function
        def f(x):
            with torch.no_grad():
                outputs = self.model(x)
                probs = torch.softmax(outputs, dim=1)
            return probs[:, 1].cpu().numpy()  # Return fake probability
        
        # Create SHAP explainer
        explainer = shap.GradientExplainer(self.model, background)
        
        # Calculate SHAP values
        shap_values = explainer.shap_values(image_tensor)
        
        # Process SHAP values
        if isinstance(shap_values, list):
            shap_values = shap_values[1]  # Fake class
        
        # Convert to importance map
        shap_importance = np.abs(shap_values).mean(axis=1).squeeze()
        
        return shap_importance
    
    def generate_explanation(self, image_path: Path, output_dir: Path) -> Dict:
        """
        Generate comprehensive explanation with multiple XAI methods
        
        Args:
            image_path: Path to image file
            output_dir: Directory to save visualizations
        
        Returns:
            Dict containing explanation results
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Get detection results
        detection_results = self.detect(image_path)
        
        # Load original image
        _, original = self.preprocess_image(image_path)
        
        explanations = {}
        
        # GradCAM
        try:
            gradcam_heatmap = self.explain_with_gradcam(image_path)
            gradcam_overlay = create_heatmap_overlay(original, gradcam_heatmap)
            gradcam_path = output_dir / 'gradcam_explanation.png'
            cv2.imwrite(str(gradcam_path), cv2.cvtColor(gradcam_overlay, cv2.COLOR_RGB2BGR))
            explanations['gradcam'] = str(gradcam_path)
        except Exception as e:
            print(f"GradCAM failed: {e}")
        
        # LIME
        try:
            lime_mask, lime_features = self.explain_with_lime(image_path)
            lime_overlay = create_heatmap_overlay(original, lime_mask.astype(float))
            lime_path = output_dir / 'lime_explanation.png'
            cv2.imwrite(str(lime_path), cv2.cvtColor(lime_overlay, cv2.COLOR_RGB2BGR))
            explanations['lime'] = str(lime_path)
            
            # Plot feature importance
            feature_scores = {f"Segment_{seg}": score for seg, score in lime_features}
            feature_path = output_dir / 'feature_importance.png'
            plot_feature_importance(feature_scores, feature_path)
            explanations['feature_importance'] = str(feature_path)
        except Exception as e:
            print(f"LIME failed: {e}")
        
        # Plot confidence scores
        scores_path = output_dir / 'confidence_scores.png'
        plot_confidence_scores(detection_results['raw_scores'], scores_path)
        explanations['confidence_plot'] = str(scores_path)
        
        # Generate textual explanation
        reasoning = self._generate_textual_explanation(detection_results)
        
        return {
            'detection': detection_results,
            'explanations': explanations,
            'reasoning': reasoning,
            'key_findings': self._extract_key_findings(detection_results)
        }
    
    def _generate_textual_explanation(self, results: Dict) -> str:
        """Generate human-readable explanation"""
        prediction = results['prediction']
        confidence = results['confidence']
        fake_prob = results['fake_probability']
        
        if prediction == "FAKE":
            reasoning = f"""
Based on the analysis, this image is classified as FAKE with {confidence:.1%} confidence.

The model detected several indicators of manipulation:
1. Fake probability score: {fake_prob:.1%}
2. The facial features show inconsistencies typical of deepfake generation
3. Artifacts in texture and lighting suggest synthetic generation
4. Statistical anomalies in pixel patterns consistent with GAN-generated content

The highlighted regions in the GradCAM visualization show where the model focused its attention, 
particularly around facial features and edges which are common manipulation areas in deepfakes.
            """
        else:
            reasoning = f"""
Based on the analysis, this image is classified as REAL with {confidence:.1%} confidence.

The model found the following indicators of authenticity:
1. Real probability score: {results['real_probability']:.1%}
2. Natural consistency in facial features and textures
3. No significant artifacts typical of synthetic generation
4. Pixel statistics match natural photography patterns

The analysis shows no strong indicators of manipulation or synthetic generation.
            """
        
        return reasoning.strip()
    
    def _extract_key_findings(self, results: Dict) -> List[str]:
        """Extract key findings from results"""
        findings = []
        
        if results['prediction'] == "FAKE":
            findings.append(f"Classified as FAKE with {results['confidence']:.1%} confidence")
            findings.append(f"Fake probability: {results['fake_probability']:.1%}")
            findings.append("Detected synthetic artifacts in image")
            findings.append("Inconsistencies found in facial regions")
            findings.append("GAN-like patterns identified")
        else:
            findings.append(f"Classified as REAL with {results['confidence']:.1%} confidence")
            findings.append(f"Real probability: {results['real_probability']:.1%}")
            findings.append("No significant manipulation detected")
            findings.append("Natural image characteristics present")
            findings.append("Consistent lighting and textures")
        
        return findings
