"""
Fingerprint matching: ORB descriptors + BFMatcher (Hamming).
Score = good_matches / max(kp_probe, kp_enrolled)
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Optional


def get_orb_descriptors(img: np.ndarray) -> tuple[list, Optional[np.ndarray]]:
    """Extract ORB keypoints and descriptors."""
    if len(img.shape) == 3:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    orb = cv2.ORB_create(nfeatures=500, scaleFactor=1.2, nlevels=8)
    kps, des = orb.detectAndCompute(img, None)
    if kps is None or des is None or len(kps) == 0:
        return [], None
    return kps, des


def match_pair(
    kp1: list, des1: np.ndarray,
    kp2: list, des2: np.ndarray,
    ratio_thresh: float = 0.75,
) -> tuple[float, list, np.ndarray]:
    """
    Match two fingerprints using ORB + BFMatcher.
    Returns: (score, good_matches, match_vis_image)
    Score = len(good_matches) / max(len(kp1), len(kp2))
    """
    if des1 is None or des2 is None or len(kp1) == 0 or len(kp2) == 0:
        return 0.0, [], np.zeros((100, 100, 3), dtype=np.uint8)
    
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
    matches = bf.knnMatch(des1, des2, k=2)
    
    good = []
    for m_n in matches:
        if len(m_n) == 2:
            m, n = m_n
            if m.distance < ratio_thresh * n.distance:
                good.append(m)
        elif len(m_n) == 1:
            good.append(m_n[0])
    
    denom = max(len(kp1), len(kp2), 1)
    score = len(good) / denom
    
    # For visualization we need two images - create placeholder if needed
    return score, good, np.array([])  # vis created in UI if both imgs available


def match_against_database(
    probe_img: np.ndarray,
    probe_kps: list,
    probe_des: Optional[np.ndarray],
    database_dir: Path,
) -> list[tuple[str, float]]:
    """
    Match probe against all images in database_dir.
    Returns list of (filename, score) sorted by score descending.
    """
    if probe_des is None or len(probe_kps) == 0:
        return []
    results = []
    db_path = Path(database_dir)
    if not db_path.exists():
        return results
    
    for p in db_path.glob("*"):
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp", ".tiff"}:
            try:
                img = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
                if img is None:
                    continue
                kp2, des2 = get_orb_descriptors(img)
                score, _, _ = match_pair(probe_kps, probe_des, kp2, des2)
                results.append((p.name, score))
            except Exception:
                continue
    
    results.sort(key=lambda x: x[1], reverse=True)
    return results


def draw_matches(
    img1: np.ndarray, kp1: list, img2: np.ndarray, kp2: list,
    matches: list,
) -> np.ndarray:
    """Draw match lines between two images."""
    if len(img1.shape) == 2:
        img1 = cv2.cvtColor(img1, cv2.COLOR_GRAY2BGR)
    if len(img2.shape) == 2:
        img2 = cv2.cvtColor(img2, cv2.COLOR_GRAY2BGR)
    vis = cv2.drawMatches(img1, kp1, img2, kp2, matches[:50], None, 
                          flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)
    return vis
