"""Skeletonization for minutiae extraction."""
import numpy as np
import cv2 as cv
from skimage.morphology import skeletonize as skelt


def skeletonize(image_input):
    image = np.zeros_like(image_input)
    image[image_input == 0] = 1.0
    output = np.zeros_like(image_input)
    skeleton = skelt(image)
    output[skeleton] = 255
    cv.bitwise_not(output, output)
    return output
