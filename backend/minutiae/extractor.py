"""Wrapper: extract_minutiae(image_path) -> template dict."""
import cv2 as cv
import numpy as np
from pathlib import Path

from .normalization import normalize
from .segmentation import create_segmented_and_variance_images
from .orientation import calculate_angles
from .frequency import ridge_freq
from .gabor_filter import gabor_filter
from .skeletonize import skeletonize
from .crossing_number import calculate_minutiaes


BLOCK_SIZE = 16


def extract_minutiae(image_path, return_visualization=False):
    """
    Extract minutiae from fingerprint image.
    Returns: {
        terminations: [{x, y, angle}, ...],
        bifurcations: [{x, y, angle}, ...],
        total: int,
        quality?: str,
        pipeline_steps?: {...}  # if return_visualization
    }
    """
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    img = cv.imread(str(path), cv.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError(f"Cannot read image: {image_path}")

    if img.size == 0:
        raise ValueError("Empty image")

    # Pipeline (matches Karanraj06)
    normalized_img = normalize(img.copy(), 100.0, 100.0)
    segmented_img, normim, mask = create_segmented_and_variance_images(
        normalized_img, BLOCK_SIZE, 0.2
    )
    angles = calculate_angles(normalized_img, W=BLOCK_SIZE, smoth=False)

    try:
        freq = ridge_freq(normim, mask, angles, BLOCK_SIZE, kernel_size=5, minWaveLength=5, maxWaveLength=15)
    except Exception:
        freq = mask * 0.1  # fallback

    gabor_img = gabor_filter(normim, angles, freq)
    thin_image = skeletonize(gabor_img)
    vis_img, minutiae_list = calculate_minutiaes(thin_image, kernel_size=3, angles=angles, block_size=BLOCK_SIZE)

    terminations = [{"x": m["x"], "y": m["y"], "angle": m["angle"]} for m in minutiae_list if m["type"] == "ending"]
    bifurcations = [{"x": m["x"], "y": m["y"], "angle": m["angle"]} for m in minutiae_list if m["type"] == "bifurcation"]

    result = {
        "terminations": terminations,
        "bifurcations": bifurcations,
        "all": minutiae_list,
        "total": len(minutiae_list),
    }

    if return_visualization:
        result["pipeline_steps"] = {
            "original": img,
            "normalized": normalized_img,
            "segmented": segmented_img,
            "gabor": gabor_img,
            "skeleton": thin_image,
            "minutiae_overlay": vis_img,
        }

    return result
