"""Image normalization - reduces gray level variance along ridges."""
import numpy as np


def normalizePixel(val, m, v, m0, v0):
    x = np.sqrt((v0 * ((val - m) ** 2)) / v)
    if val < m:
        return m0 - x
    return m0 + x


def normalize(img, m0, v0):
    m = np.mean(img)
    v = np.std(img) ** 2
    (w, h) = img.shape
    normalizedImg = img.copy()
    for i in range(w):
        for j in range(h):
            normalizedImg[i, j] = normalizePixel(img[i, j], m, v, m0, v0)
    return normalizedImg
