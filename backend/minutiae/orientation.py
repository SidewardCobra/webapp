"""Orientation / directional map calculation."""
import math
import numpy as np
import cv2 as cv


def calculate_angles(im, W, smoth=False):
    (y, x) = im.shape
    ySobel = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]).astype(np.int32)
    xSobel = np.transpose(ySobel).astype(np.int32)

    result = [[] for i in range(1, y, W)]
    Gx_ = cv.filter2D(im / 125, -1, ySobel) * 125
    Gy_ = cv.filter2D(im / 125, -1, xSobel) * 125

    for j in range(1, y, W):
        for i in range(1, x, W):
            nominator = 0
            denominator = 0
            for l in range(j, min(j + W, y - 1)):
                for k in range(i, min(i + W, x - 1)):
                    Gx = round(Gx_[l, k])
                    Gy = round(Gy_[l, k])
                    nominator += 2 * Gx * Gy
                    denominator += Gx ** 2 - Gy ** 2

            if nominator or denominator:
                angle = (math.pi + math.atan2(nominator, denominator)) / 2
                result[int((j - 1) // W)].append(angle)
            else:
                result[int((j - 1) // W)].append(0)

    result = np.array(result)

    if smoth:
        result = smooth_angles(result)

    return result


def gauss(x, y):
    ssigma = 1.0
    return (1 / (2 * math.pi * ssigma)) * math.exp(-(x * x + y * y) / (2 * ssigma))


def kernel_from_function(size, f):
    kernel = [[] for _ in range(size)]
    for i in range(size):
        for j in range(size):
            kernel[i].append(f(i - size / 2, j - size / 2))
    return kernel


def smooth_angles(angles):
    angles = np.array(angles)
    cos_angles = np.cos(angles.copy() * 2)
    sin_angles = np.sin(angles.copy() * 2)
    kernel = np.array(kernel_from_function(5, gauss))
    cos_angles = cv.filter2D(cos_angles / 125, -1, kernel) * 125
    sin_angles = cv.filter2D(sin_angles / 125, -1, kernel) * 125
    return np.arctan2(sin_angles, cos_angles) / 2


def get_line_ends(i, j, W, tang):
    if -1 <= tang <= 1:
        begin = (i, int((-W / 2) * tang + j + W / 2))
        end = (i + W, int((W / 2) * tang + j + W / 2))
    else:
        begin = (int(i + W / 2 + W / (2 * tang)), j + W // 2)
        end = (int(i + W / 2 - W / (2 * tang)), j - W // 2)
    return begin, end


def visualize_angles(im, mask, angles, W):
    (y, x) = im.shape
    result = cv.cvtColor(np.zeros(im.shape, np.uint8), cv.COLOR_GRAY2RGB)
    mask_threshold = (W - 1) ** 2
    for i in range(1, x, W):
        for j in range(1, y, W):
            radian = np.sum(mask[j - 1:j + W, i - 1:i + W])
            if radian > mask_threshold:
                tang = math.tan(angles[(j - 1) // W][(i - 1) // W])
                begin, end = get_line_ends(i, j, W, tang)
                cv.line(result, begin, end, color=150)
    return result


def get_angle_at_point(angles, x, y, W):
    """Get orientation angle (radians) at pixel (x, y)."""
    if angles is None or angles.size == 0:
        return 0.0
    rows, cols = angles.shape
    bi = min(max(int(y // W), 0), rows - 1)
    bj = min(max(int(x // W), 0), cols - 1)
    return float(angles[bi, bj])
