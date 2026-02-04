"""
Symbolization: Map ORB keypoints to formal language alphabet Σ = {E, B, L, A}
E = ridge ending, B = bifurcation, L = loop-like, A = arch-like
Heuristic based on keypoint response, orientation, and local pattern.
"""

import cv2
import numpy as np
from typing import Optional


ALPHABET = ["E", "B", "L", "A"]


def extract_keypoints_and_symbolize(img: np.ndarray) -> tuple[list, Optional[np.ndarray], list[str], list]:
    """
    Extract ORB keypoints and map to symbols {E, B, L, A}.
    Returns (keypoints, descriptors, symbol_sequence, kp_symbol_pairs).
    symbol_sequence is sorted by x coordinate.
    """
    # Use ORB for keypoints (robust, no external dependencies)
    orb = cv2.ORB_create(nfeatures=500, scaleFactor=1.2, nlevels=8)
    kps, des = orb.detectAndCompute(img, None)
    
    if kps is None or len(kps) == 0:
        return [], None, [], []
    
    if des is None:
        des = np.array([])
    
    # Map each keypoint to symbol using heuristic
    # Heuristic: use response, angle (orientation), and local structure proxy
    symbols = []
    kp_symbol_pairs = []
    
    for i, kp in enumerate(kps):
        # Angle in degrees (0-360) - ORB gives -1 if not defined, use pt position as proxy
        angle = kp.angle if kp.angle >= 0 else (np.arctan2(kp.pt[1], kp.pt[0]) * 180 / np.pi) % 360
        response = kp.response
        size = kp.size
        
        # Normalize response for comparison (ORB response varies)
        resp_norm = min(response / 100.0, 1.0) if response > 0 else 0.5
        
        # Heuristic mapping (pedagogical):
        # E (ending): high response, vertical-ish angle (60-120 or 240-300)
        # B (bifurcation): medium response, horizontal-ish
        # L (loop): low angle (0-60), medium response
        # A (arch): high angle (120-180), lower response
        angle_rad = angle * np.pi / 180
        
        if 60 <= angle <= 120 or 240 <= angle <= 300:
            sym = "E"  # vertical ridge ending
        elif 0 <= angle <= 45 or 315 <= angle <= 360:
            sym = "L"  # loop-like (curved)
        elif 135 <= angle <= 225:
            sym = "A"  # arch-like
        else:
            sym = "B"  # bifurcation (default for diagonal)
        
        # Refine with response: very high response -> E, very low -> A
        if resp_norm > 0.8:
            sym = "E"
        elif resp_norm < 0.3 and sym == "B":
            sym = "A"
        
        symbols.append(sym)
        kp_symbol_pairs.append((kp, sym))
    
    # Sort by x coordinate to form a left-to-right sequence (word)
    sorted_pairs = sorted(kp_symbol_pairs, key=lambda p: p[0].pt[0])
    sequence = [s for _, s in sorted_pairs]
    
    # Limit sequence length for DFA (keep first 20 symbols for readability)
    sequence = sequence[:20]
    
    return kps, des, sequence, kp_symbol_pairs


def symbolize(img: np.ndarray) -> tuple[str, list, Optional[np.ndarray], tuple]:
    """
    Full symbolization pipeline.
    Returns: (word_string, symbol_sequence, kp_vis_image, (keypoints, descriptors))
    word_string e.g. "E B B L A"
    """
    kps, des, sequence, _ = extract_keypoints_and_symbolize(img)
    
    if not sequence:
        return "ε", [], None, (kps, des)
    
    word = " ".join(sequence)
    
    # Visualization: draw keypoints on image
    vis = cv2.drawKeypoints(img, kps, None, color=(0, 255, 0), flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)
    
    return word, sequence, vis, (kps, des)
