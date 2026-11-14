import numpy as np
import pywt

def frame_audio(x, n_frames):
    ls = 16 * (len(x) // (16 * n_frames))    # 论文公式(1)：帧长取16的倍数
    return np.asarray(x[: ls * n_frames], dtype=np.float64).reshape(n_frames, ls)

def embed_frame(xi, bit, snr0, wavelet="haar"):
    coeffs = pywt.wavedec(xi, wavelet, level=3)   # 三级DWT
    ca3 = coeffs[0]                                # 低频近似系数
    x1, x2 = ca3[0::2].copy(), ca3[1::2].copy()    # 奇偶子采样
    lam1, lam2 = np.linalg.norm(x1), np.linalg.norm(x2)   # 奇异值=向量二范数
    delta = np.sqrt(10 ** (-snr0 / 10) * (lam1**2 + lam2**2))  # 自适应量化
    m = 0.5 * (lam1 + lam2)
    if bit == 1:                                   # 差分嵌入：谁大谁小编码比特
        l1n, l2n = m + delta, m - delta
    else:
        l1n, l2n = m - delta, m + delta
    if lam1 > 0: x1 *= l1n / lam1                  # 修改奇异值≡缩放向量
    if lam2 > 0: x2 *= l2n / lam2
    ca3n = np.empty_like(ca3)
    ca3n[0::2], ca3n[1::2] = x1, x2                # 逆子采样拼回
    coeffs[0] = ca3n
    return pywt.waverec(coeffs, wavelet)[: len(xi)]

def embed(audio, wm_bits, snr0=30.0):
    frames = frame_audio(audio, len(wm_bits))
    out = [embed_frame(f, int(b), snr0) for f, b in zip(frames, wm_bits)]
    return np.concatenate(out)