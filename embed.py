import numpy as np
import pywt

def frame_audio(x, n_frames):
    ls = 16 * (len(x) // (16 * n_frames))    # 论文公式（5）：帧长取16的倍数
    return np.asarray(x[: ls * n_frames], dtype=np.float64).reshape(n_frames, ls)

def embed_frame(xi, bit, snr0, wavelet="haar", delta_floor=0.0):
    coeffs = pywt.wavedec(xi, wavelet, level=3)   # 三级DWT
    ca3 = coeffs[0]                                # 低频近似系数
    x1, x2 = ca3[0::2].copy(), ca3[1::2].copy()    # 奇偶子采样
    lam1, lam2 = np.linalg.norm(x1), np.linalg.norm(x2)   # 奇异值=向量二范数
    delta = np.sqrt(10 ** (-snr0 / 10) * (lam1**2 + lam2**2))  # 自适应量化
    delta = max(delta, delta_floor)                            # 改进1：下限保护
    m = 0.5 * (lam1 + lam2)
    if bit == 1:                                   # 差分嵌入：谁大谁小编码比特
        l1n, l2n = m + delta, m - delta
    else:
        l1n, l2n = m - delta, m + delta
    if lam1 > 1e-9:
        x1 *= l1n / lam1                  # 修改奇异值≡缩放向量
    if lam2 > 1e-9:
        x2 *= l2n / lam2
    if lam1 <= 1e-9 and lam2 <= 1e-9 and delta_floor > 0:
        # 改进2：纯静音帧无法缩放嵌入，改为叠加确定性伪随机扰动
        n = len(x1)
        rng = np.random.default_rng(2024)          # 固定种子，收发双方一致
        r = rng.choice([-1.0, 1.0], size=n)
        r /= np.linalg.norm(r)                     # 单位向量
        g = 3.0 * delta_floor                      # 扰动强度 = 3倍下限
        if bit == 1:
            x1 = x1 + g * r                         # 只加在奇子向量 → d > 0
        else:
            x2 = x2 + g * r                         # 只加在偶子向量 → d < 0
    ca3n = np.empty_like(ca3)
    ca3n[0::2], ca3n[1::2] = x1, x2                # 逆子采样拼回
    coeffs[0] = ca3n
    return pywt.waverec(coeffs, wavelet)[: len(xi)]

def embed(audio, wm_bits, snr0=30.0, floor_ratio=0.0):
    frames = frame_audio(audio, len(wm_bits))
    floor = 0.0
    if floor_ratio > 0:                       # 改进模式：Δ 下限 = 中位数×比例
        deltas = []
        for f in frames:
            ca3 = pywt.wavedec(f, "haar", level=3)[0]
            l1 = np.linalg.norm(ca3[0::2]); l2 = np.linalg.norm(ca3[1::2])
            deltas.append(np.sqrt(10 ** (-snr0 / 10) * (l1**2 + l2**2)))
        floor = floor_ratio * float(np.median(deltas))
    out = [embed_frame(f, int(b), snr0, delta_floor=floor) for f, b in zip(frames, wm_bits)]
    return np.concatenate(out)