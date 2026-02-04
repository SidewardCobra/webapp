"""Crossing number method for ridge endings and bifurcations detection."""
import cv2 as cv
import numpy as np


def minutiae_at(pixels, i, j, kernel_size):
    if pixels[i][j] == 1:
        if kernel_size == 3:
            cells = [
                (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1),
            ]
        else:
            cells = [
                (-2, -2), (-2, -1), (-2, 0), (-2, 1), (-2, 2), (-1, 2), (0, 2), (1, 2), (2, 2),
                (2, 1), (2, 0), (2, -1), (2, -2), (1, -2), (0, -2), (-1, -2), (-2, -2),
            ]

        values = [pixels[i + l][j + k] for k, l in cells]
        crossings = 0
        for k in range(len(values) - 1):
            crossings += abs(values[k] - values[k + 1])
        crossings //= 2

        if crossings == 1:
            return "ending"
        if crossings == 3:
            return "bifurcation"
    return "none"


def _get_angle_at(angles, x, y, W):
    if angles is None or angles.size == 0:
        return 0.0
    rows, cols = angles.shape
    bi = min(max(int(y // W), 0), rows - 1)
    bj = min(max(int(x // W), 0), cols - 1)
    return float(angles[bi, bj])


def calculate_minutiaes(im, kernel_size=3, angles=None, block_size=16):
    """
    Extract minutiae and return both visualization image and structured data.
    Returns: (vis_image, minutiae_list)
    minutiae_list: [{"x": int, "y": int, "type": "ending"|"bifurcation", "angle": float}, ...]
    """
    biniry_image = np.zeros_like(im)
    biniry_image[im < 10] = 1.0
    biniry_image = biniry_image.astype(np.int8)

    (y, x) = im.shape
    result = cv.cvtColor(im, cv.COLOR_GRAY2RGB)
    colors = {"ending": (150, 0, 0), "bifurcation": (0, 150, 0)}

    minutiae_list = []

    for i in range(1, x - kernel_size // 2):
        for j in range(1, y - kernel_size // 2):
            minutiae = minutiae_at(biniry_image, j, i, kernel_size)
            if minutiae != "none":
                cv.circle(result, (i, j), radius=2, color=colors[minutiae], thickness=2)
                angle = _get_angle_at(angles, i, j, block_size) if angles is not None else 0.0
                minutiae_list.append({
                    "x": int(i),
                    "y": int(j),
                    "type": minutiae,
                    "angle": round(float(angle), 4),
                })

    return result, minutiae_list
