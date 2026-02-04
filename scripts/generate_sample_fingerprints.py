"""
Generate synthetic fingerprint-like images for demo.
Creates ridge patterns that produce ORB keypoints.
"""

import cv2
import numpy as np
from pathlib import Path


def generate_ridge_pattern(w: int = 300, h: int = 400, seed: int = 0) -> np.ndarray:
    """Create a synthetic fingerprint-like ridge pattern."""
    np.random.seed(seed)
    img = np.zeros((h, w), dtype=np.uint8)
    
    # Base ridges (sinusoidal)
    for i in range(h):
        for j in range(w):
            # Multiple frequencies for ridge-like texture
            v = 128 + 60 * np.sin(2 * np.pi * j / 25 + i * 0.02)
            v += 30 * np.sin(2 * np.pi * i / 30)
            v += 20 * (np.random.rand() - 0.5)
            img[i, j] = np.clip(v, 0, 255).astype(np.uint8)
    
    # Add some discontinuities (like minutiae) - circles/dots
    for _ in range(8):
        cx, cy = np.random.randint(40, w - 40), np.random.randint(40, h - 40)
        cv2.circle(img, (cx, cy), 3, 200, -1)
    
    # Add arch/loop-like curvature
    img = cv2.GaussianBlur(img, (3, 3), 0.5)
    return img


def main():
    out_dir = Path(__file__).parent.parent / "database"
    out_dir.mkdir(exist_ok=True)
    
    for i in range(5):
        img = generate_ridge_pattern(seed=i * 17)
        cv2.imwrite(str(out_dir / f"sample_{i}.png"), img)
        print(f"Created {out_dir / f'sample_{i}.png'}")
    
    print(f"\nGenerated {5} sample fingerprints in {out_dir}")


if __name__ == "__main__":
    main()
