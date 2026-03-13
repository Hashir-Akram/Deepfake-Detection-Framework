"""
Visualization utilities for explainable AI results
"""
import numpy as np
import matplotlib.pyplot as plt
import cv2
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend


def create_heatmap_overlay(image: np.ndarray, heatmap: np.ndarray, alpha: float = 0.4) -> np.ndarray:
    """
    Create overlay of heatmap on original image
    
    Args:
        image: Original image (H, W, 3)
        heatmap: Heatmap values (H, W)
        alpha: Transparency of heatmap
    
    Returns:
        np.ndarray: Image with heatmap overlay
    """
    # Normalize heatmap
    heatmap = (heatmap - heatmap.min()) / (heatmap.max() - heatmap.min() + 1e-8)
    
    # Resize heatmap to match image size
    if heatmap.shape[:2] != image.shape[:2]:
        heatmap = cv2.resize(heatmap, (image.shape[1], image.shape[0]))
    
    # Apply colormap
    heatmap_colored = cv2.applyColorMap(np.uint8(255 * heatmap), cv2.COLORMAP_JET)
    
    # Convert image to BGR if needed
    if len(image.shape) == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    elif image.shape[2] == 4:
        image = cv2.cvtColor(image, cv2.COLOR_RGBA2BGR)
    
    # Ensure image is uint8
    if image.dtype != np.uint8:
        image = np.uint8(255 * (image - image.min()) / (image.max() - image.min() + 1e-8))
    
    # Overlay
    overlay = cv2.addWeighted(image, 1 - alpha, heatmap_colored, alpha, 0)
    
    return overlay


def plot_confidence_scores(scores: Dict[str, float], output_path: Path):
    """
    Plot confidence scores as bar chart
    
    Args:
        scores: Dictionary of metric names and scores
        output_path: Path to save the plot
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    
    metrics = list(scores.keys())
    values = list(scores.values())
    colors = ['#2ecc71' if v > 0.5 else '#e74c3c' for v in values]
    
    bars = ax.barh(metrics, values, color=colors, alpha=0.7)
    ax.set_xlabel('Confidence Score', fontsize=12)
    ax.set_title('Detection Confidence Scores', fontsize=14, fontweight='bold')
    ax.set_xlim(0, 1)
    
    # Add value labels
    for i, (bar, value) in enumerate(zip(bars, values)):
        ax.text(value + 0.02, i, f'{value:.3f}', va='center', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_feature_importance(features: Dict[str, float], output_path: Path, top_n: int = 15):
    """
    Plot feature importance
    
    Args:
        features: Dictionary of feature names and importance scores
        output_path: Path to save the plot
        top_n: Number of top features to display
    """
    # Sort features by absolute importance
    sorted_features = sorted(features.items(), key=lambda x: abs(x[1]), reverse=True)[:top_n]
    
    names = [f[0] for f in sorted_features]
    values = [f[1] for f in sorted_features]
    colors = ['#e74c3c' if v < 0 else '#2ecc71' for v in values]
    
    fig, ax = plt.subplots(figsize=(12, 8))
    bars = ax.barh(names, values, color=colors, alpha=0.7)
    ax.set_xlabel('Feature Importance', fontsize=12)
    ax.set_title(f'Top {top_n} Feature Importance for Detection', fontsize=14, fontweight='bold')
    ax.axvline(x=0, color='black', linestyle='-', linewidth=0.8)
    
    # Add value labels
    for bar, value in zip(bars, values):
        x_pos = value + (0.01 if value >= 0 else -0.01)
        ha = 'left' if value >= 0 else 'right'
        ax.text(x_pos, bar.get_y() + bar.get_height()/2, f'{value:.3f}', 
                va='center', ha=ha, fontsize=9)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_temporal_analysis(temporal_scores: List[float], output_path: Path, 
                          frame_indices: Optional[List[int]] = None):
    """
    Plot temporal analysis for video
    
    Args:
        temporal_scores: List of scores per frame/segment
        output_path: Path to save the plot
        frame_indices: Optional list of frame indices
    """
    if frame_indices is None:
        frame_indices = list(range(len(temporal_scores)))
    
    fig, ax = plt.subplots(figsize=(14, 6))
    
    # Plot scores
    ax.plot(frame_indices, temporal_scores, linewidth=2, color='#3498db', marker='o', 
            markersize=4, label='Fake Probability')
    ax.axhline(y=0.5, color='#e74c3c', linestyle='--', linewidth=2, label='Threshold')
    ax.fill_between(frame_indices, temporal_scores, 0.5, 
                     where=np.array(temporal_scores) > 0.5, 
                     color='#e74c3c', alpha=0.3, label='Likely Fake')
    ax.fill_between(frame_indices, temporal_scores, 0.5, 
                     where=np.array(temporal_scores) <= 0.5, 
                     color='#2ecc71', alpha=0.3, label='Likely Real')
    
    ax.set_xlabel('Frame/Segment Index', fontsize=12)
    ax.set_ylabel('Fake Probability', fontsize=12)
    ax.set_title('Temporal Analysis: Frame-by-Frame Detection', fontsize=14, fontweight='bold')
    ax.set_ylim(0, 1)
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def plot_spectrogram_analysis(spectrogram: np.ndarray, anomaly_mask: Optional[np.ndarray], 
                              output_path: Path):
    """
    Plot spectrogram with anomaly highlights
    
    Args:
        spectrogram: Spectrogram data (freq x time)
        anomaly_mask: Optional mask highlighting anomalies
        output_path: Path to save the plot
    """
    fig, axes = plt.subplots(2 if anomaly_mask is not None else 1, 1, 
                             figsize=(14, 8 if anomaly_mask is not None else 6))
    
    if anomaly_mask is None:
        axes = [axes]
    
    # Plot spectrogram
    im1 = axes[0].imshow(spectrogram, aspect='auto', origin='lower', cmap='viridis')
    axes[0].set_xlabel('Time', fontsize=12)
    axes[0].set_ylabel('Frequency', fontsize=12)
    axes[0].set_title('Audio Spectrogram', fontsize=14, fontweight='bold')
    plt.colorbar(im1, ax=axes[0], label='Magnitude (dB)')
    
    # Plot anomaly mask if provided
    if anomaly_mask is not None:
        im2 = axes[1].imshow(anomaly_mask, aspect='auto', origin='lower', cmap='Reds', alpha=0.8)
        axes[1].set_xlabel('Time', fontsize=12)
        axes[1].set_ylabel('Frequency', fontsize=12)
        axes[1].set_title('Detected Anomalies (Red = Suspicious)', fontsize=14, fontweight='bold')
        plt.colorbar(im2, ax=axes[1], label='Anomaly Score')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def create_summary_report(results: Dict, output_path: Path):
    """
    Create a visual summary report
    
    Args:
        results: Detection results dictionary
        output_path: Path to save the report
    """
    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)
    
    # Title
    fig.suptitle(f"Deepfake Detection Report - {results.get('file_type', 'Unknown').upper()}", 
                 fontsize=18, fontweight='bold', y=0.98)
    
    # Overall prediction
    ax1 = fig.add_subplot(gs[0, :])
    ax1.axis('off')
    
    prediction = results.get('prediction', 'Unknown')
    confidence = results.get('confidence', 0.0)
    color = '#e74c3c' if prediction == 'FAKE' else '#2ecc71'
    
    ax1.text(0.5, 0.7, f"Prediction: {prediction}", 
             ha='center', va='center', fontsize=32, fontweight='bold', color=color)
    ax1.text(0.5, 0.3, f"Confidence: {confidence:.2%}", 
             ha='center', va='center', fontsize=24, color=color)
    
    # Detailed scores
    if 'scores' in results and results['scores']:
        ax2 = fig.add_subplot(gs[1, 0])
        scores = results['scores']
        labels = list(scores.keys())
        values = list(scores.values())
        colors_list = ['#2ecc71' if v < 0.5 else '#e74c3c' for v in values]
        
        ax2.barh(labels, values, color=colors_list, alpha=0.7)
        ax2.set_xlabel('Score')
        ax2.set_title('Detailed Metrics', fontweight='bold')
        ax2.set_xlim(0, 1)
    
    # Key findings
    ax3 = fig.add_subplot(gs[1, 1])
    ax3.axis('off')
    
    if 'explanation' in results and 'key_findings' in results['explanation']:
        findings = results['explanation']['key_findings']
        findings_text = '\n'.join([f"• {finding}" for finding in findings[:5]])
        ax3.text(0.05, 0.95, "Key Findings:", fontsize=14, fontweight='bold', va='top')
        ax3.text(0.05, 0.80, findings_text, fontsize=10, va='top', wrap=True)
    
    # Explanation text
    ax4 = fig.add_subplot(gs[2, :])
    ax4.axis('off')
    
    if 'explanation' in results and 'reasoning' in results['explanation']:
        reasoning = results['explanation']['reasoning']
        ax4.text(0.05, 0.95, "Detailed Explanation:", fontsize=14, fontweight='bold', va='top')
        ax4.text(0.05, 0.75, reasoning, fontsize=10, va='top', wrap=True)
    
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
