"""Minutiae-based matching: nearest-neighbor with distance/angle tolerance."""

import math
from typing import List, Dict, Tuple


def _normalize_coords(points: List[Dict]) -> List[Dict]:
    """
    Normalise les coordonnées par la bounding box pour permettre la comparaison
    d'images de résolution/cadrage différents (même doigt, photos différentes).
    """
    if not points:
        return []
    xs = [p["x"] for p in points]
    ys = [p["y"] for p in points]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    w = max(max_x - min_x, 1)
    h = max(max_y - min_y, 1)
    return [
        {
            **p,
            "x": (p["x"] - min_x) / w * 100,
            "y": (p["y"] - min_y) / h * 100,
        }
        for p in points
    ]


def _dist(p1: Dict, p2: Dict) -> float:
    return math.sqrt((p1["x"] - p2["x"]) ** 2 + (p1["y"] - p2["y"]) ** 2)


def _angle_diff(a1: float, a2: float) -> float:
    """Angular difference in radians [0, pi]."""
    d = abs(a1 - a2)
    while d > math.pi:
        d -= 2 * math.pi
    return abs(d)


def match_minutiae(
    probe: List[Dict],
    reference: List[Dict],
    distance_eps: float = 15.0,
    angle_eps: float = 0.5,
) -> Tuple[float, List[Tuple[int, int]]]:
    """
    Match probe minutiae against reference.
    probe, reference: lists of {x, y, angle, type?}
    Returns: (score, matched_pairs)
    score = matched_pairs / max(len(probe), len(reference))
    matched_pairs: [(probe_idx, ref_idx), ...]
    """
    if not probe or not reference:
        return 0.0, []

    matched = []
    used_ref = set()

    for pi, pm in enumerate(probe):
        best_ref = None
        best_dist = distance_eps
        best_angle_diff = angle_eps

        for ri, rm in enumerate(reference):
            if ri in used_ref:
                continue
            d = _dist(pm, rm)
            if d > distance_eps:
                continue
            ad = _angle_diff(pm.get("angle", 0), rm.get("angle", 0))
            if ad > angle_eps:
                continue
            if d < best_dist and ad < best_angle_diff:
                best_dist = d
                best_angle_diff = ad
                best_ref = ri

        if best_ref is not None:
            matched.append((pi, best_ref))
            used_ref.add(best_ref)

    denom = max(len(probe), len(reference), 1)
    score = len(matched) / denom
    return score, matched


def match_templates(
    probe_template: Dict,
    ref_template: Dict,
    distance_eps: float = 15.0,
    angle_eps: float = 0.5,
) -> Tuple[float, List[Tuple[Dict, Dict]]]:
    """
    Match two templates (from extract_minutiae output).
    Returns: (score, [(probe_minutia, ref_minutia), ...])
    """
    probe_all = probe_template.get("all", [])
    ref_all = ref_template.get("all", [])

    if not probe_all:
        probe_all = (
            probe_template.get("terminations", []) + probe_template.get("bifurcations", [])
        )
    if not ref_all:
        ref_all = (
            ref_template.get("terminations", []) + ref_template.get("bifurcations", [])
        )

    probe_norm = _normalize_coords(probe_all)
    ref_norm = _normalize_coords(ref_all)
    score, pairs = match_minutiae(probe_norm, ref_norm, distance_eps, angle_eps)
    matched_pairs = [(probe_all[i], ref_all[j]) for i, j in pairs]
    return score, matched_pairs
