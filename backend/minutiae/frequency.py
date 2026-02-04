"""Ridge frequency estimation."""
import numpy as np
import math
import scipy.ndimage


def frequest(im, orientim, kernel_size, minWaveLength, maxWaveLength):
    rows, cols = np.shape(im)
    cosorient = np.cos(2 * orientim)
    sinorient = np.sin(2 * orientim)
    block_orient = math.atan2(sinorient, cosorient) / 2

    rotim = scipy.ndimage.rotate(
        im, block_orient / np.pi * 180 + 90,
        axes=(1, 0), reshape=False, order=3, mode="nearest"
    )

    cropsze = int(np.fix(rows / np.sqrt(2)))
    offset = int(np.fix((rows - cropsze) / 2))
    rotim = rotim[offset:offset + cropsze][:, offset:offset + cropsze]

    ridge_sum = np.sum(rotim, axis=0)
    dilation = scipy.ndimage.grey_dilation(
        ridge_sum, kernel_size, structure=np.ones(kernel_size)
    )
    ridge_noise = np.abs(dilation - ridge_sum)
    peak_thresh = 2
    maxpts = (ridge_noise < peak_thresh) & (ridge_sum > np.mean(ridge_sum))
    maxind = np.where(maxpts)
    try:
        _, no_of_peaks = np.shape(maxind)
    except ValueError:
        no_of_peaks = 0

    if no_of_peaks < 2:
        freq_block = np.zeros(im.shape)
    else:
        waveLength = (maxind[0][-1] - maxind[0][0]) / (no_of_peaks - 1)
        if minWaveLength <= waveLength <= maxWaveLength:
            freq_block = 1 / np.double(waveLength) * np.ones(im.shape)
        else:
            freq_block = np.zeros(im.shape)
    return freq_block


def ridge_freq(im, mask, orient, block_size, kernel_size=5, minWaveLength=5, maxWaveLength=15):
    rows, cols = im.shape
    freq = np.zeros((rows, cols))

    for row in range(0, rows - block_size, block_size):
        for col in range(0, cols - block_size, block_size):
            image_block = im[row:row + block_size][:, col:col + block_size]
            angle_block = orient[row // block_size][col // block_size]
            if angle_block is not None and not (isinstance(angle_block, float) and np.isnan(angle_block)):
                freq[row:row + block_size, col:col + block_size] = frequest(
                    image_block, angle_block, kernel_size, minWaveLength, maxWaveLength
                )

    freq = freq * mask
    freq_1d = np.reshape(freq, (1, rows * cols))
    ind = np.where(freq_1d > 0)
    non_zero = freq_1d[0][ind]
    if non_zero.size > 0:
        medianfreq = np.median(non_zero) * mask
    else:
        medianfreq = freq
    return medianfreq
