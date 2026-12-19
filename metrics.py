import numpy as np

def snr(orig, wm):
    orig = np.asarray(orig, dtype=np.float64); wm = np.asarray(wm, dtype=np.float64)
    return 10 * np.log10(np.sum(orig**2) / np.sum((orig - wm)**2))

def ber(orig_bits, ext_bits):
    a = np.asarray(orig_bits).ravel(); b = np.asarray(ext_bits).ravel()
    return float(np.mean(a != b) * 100)

def nc(orig_img, ext_img):
    a = np.asarray(orig_img, dtype=np.float64).ravel()
    b = np.asarray(ext_img, dtype=np.float64).ravel()
    return float(np.sum(a * b) / (np.sqrt(np.sum(a**2) * np.sum(b**2)) + 1e-12))