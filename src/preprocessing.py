"""
Preprocessing pipeline for fingerprint images.
Steps: grayscale → CLAHE/normalization → binarization → skeletonization
"""

import cv2
import numpy as np
from skimage.morphology import skeletonize


def preprocess(img: np.ndarray) -> tuple[dict[str, np.ndarray], np.ndarray]:
    """
    Run full preprocessing pipeline.
    Returns dict of intermediate images for UI display, and final skeleton.
    """
    steps = {}
    
    # 1. Grayscale
    if len(img.shape) == 3:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        gray = img.copy()
    steps["grayscale"] = gray
    
    # 2. CLAHE (Contrast Limited Adaptive Histogram Equalization)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    normalized = clahe.apply(gray)
    steps["normalization"] = normalized
    
    # 3. Adaptive binarization (Otsu as fallback)
    binary = cv2.adaptiveThreshold(
        normalized, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV, 11, 2
    )
    # Optional: Otsu if adaptive gives poor result
    if np.mean(binary) < 50 or np.mean(binary) > 200:
        _, binary = cv2.threshold(normalized, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
    steps["binarization"] = binary
    
    # 4. Skeletonization / thinning
    # skimage expects 0/1 range
    binary_01 = (binary / 255).astype(np.uint8)
    skeleton = skeletonize(binary_01).astype(np.uint8)
    skeleton = (skeleton * 255).astype(np.uint8)
    steps["skeletonization"] = skeleton
    
    return steps, skeleton


def images_to_display(steps: dict[str, np.ndarray]) -> list[tuple[str, np.ndarray]]:
    """Convert step dict to list of (label, image) for Gradio gallery."""
    labels = [
        ("1. Grayscale", "grayscale"),
        ("2. Normalization (CLAHE)", "normalization"),
        ("3. Binarization", "binarization"),
        ("4. Skeletonization", "skeletonization"),
    ]
    return [(lbl, steps[key]) for lbl, key in labels if key in steps]
