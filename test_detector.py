"""
Simple test script to verify the framework is working
"""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
from config import Config
from detectors.image_detector import ImageDeepfakeDetector


def create_test_image():
    """Create a simple test image"""
    img = Image.new('RGB', (224, 224), color='white')
    draw = ImageDraw.Draw(img)
    draw.ellipse([50, 50, 174, 174], fill='blue')
    draw.rectangle([75, 100, 149, 120], fill='red')
    return img


def test_image_detection():
    """Test image detection"""
    print("Testing Image Detection...")
    print("-" * 50)
    
    # Create directories
    Config.create_directories()
    
    # Create test image
    test_image = create_test_image()
    test_path = Path('test_image.jpg')
    test_image.save(test_path)
    print(f"✓ Created test image: {test_path}")
    
    # Initialize detector
    detector = ImageDeepfakeDetector()
    print("✓ Initialized image detector")
    
    # Run detection
    output_dir = Config.RESULTS_FOLDER / 'test'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("Running detection and explanation generation...")
    results = detector.generate_explanation(test_path, output_dir)
    
    # Print results
    print("\n" + "="*50)
    print("DETECTION RESULTS")
    print("="*50)
    print(f"Prediction: {results['detection']['prediction']}")
    print(f"Confidence: {results['detection']['confidence']:.2%}")
    print(f"Fake Probability: {results['detection']['fake_probability']:.2%}")
    print(f"Real Probability: {results['detection']['real_probability']:.2%}")
    
    print("\n" + "="*50)
    print("KEY FINDINGS")
    print("="*50)
    for i, finding in enumerate(results['key_findings'], 1):
        print(f"{i}. {finding}")
    
    print("\n" + "="*50)
    print("EXPLANATIONS GENERATED")
    print("="*50)
    for name, path in results['explanations'].items():
        print(f"✓ {name}: {path}")
    
    print("\n" + "="*50)
    print("DETAILED REASONING")
    print("="*50)
    print(results['reasoning'])
    
    print("\n" + "="*50)
    print("TEST COMPLETE")
    print("="*50)
    print(f"All results saved to: {output_dir}")
    
    # Cleanup
    test_path.unlink()
    print("\n✓ Test completed successfully!")


if __name__ == "__main__":
    try:
        test_image_detection()
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
