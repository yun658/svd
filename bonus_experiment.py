import numpy as np
import librosa, soundfile as sf
import pywt
from utils import image_to_bits
from embed import embed, frame_audio
from chaos import encrypt
from attacks import awgn

SR = 44100

# 1. 在开头人为插入 1 秒静音，模拟真实语音的停顿段
y, _ = librosa.load("data/processed/Future.wav", sr=SR, mono=True)
y_sil = y.copy()
y_sil[:SR] = 0.0
sf.write("data/processed/Future_silence.wav", y_sil, SR)

wm_bits, shape = image_to_bits("watermark.png")
enc_bits = encrypt(wm_bits)
y_wm = embed(y_sil, enc_bits, snr0=30.0)

def frame_info(xi):
    ca3 = pywt.wavedec(xi, "haar", level=3)[0]
    x1, x2 = ca3[0::2], ca3[1::2]
    d = np.linalg.norm(x1) - np.linalg.norm(x2)      # 提取依据
    E = np.linalg.norm(x1)**2 + np.linalg.norm(x2)**2  # 帧能量
    return d, E

def group_ber(attacked):
    frames = frame_audio(attacked, len(wm_bits))
    Es = np.array([frame_info(f)[1] for f in frame_audio(y_sil, len(wm_bits))])
    errs = []
    for f, b in zip(frames, enc_bits):
        d, _ = frame_info(f)
        ext = 1 if d >= 0 else 0
        errs.append(1 if ext != int(b) else 0)
    errs = np.array(errs)
    med = np.median(Es)
    low, high = errs[Es < med], errs[Es >= med]
    print(f"低能量帧({len(low)}个): BER = {low.mean()*100:.2f}%")
    print(f"高能量帧({len(high)}个): BER = {high.mean()*100:.2f}%")
    print(f"整体       : BER = {errs.mean()*100:.2f}%")

print("===== AWGN(30dB) 攻击 =====")
group_ber(awgn(y_wm, SR, 30))
print("===== AWGN(40dB) 更轻攻击 =====")
group_ber(awgn(y_wm, SR, 40))

from metrics import snr

print("===== 原方法 SNR（改进前）=====")
print(f"SNR = {snr(y_sil[:len(y_wm)], y_wm):.2f} dB")

print("===== 改进后：Δ下限 + 静音帧扰动嵌入 =====")
y_wm3 = embed(y_sil, enc_bits, snr0=30.0, floor_ratio=0.5)
print("--- AWGN(30dB) ---")
group_ber(awgn(y_wm3, SR, 30))
print(f"SNR = {snr(y_sil[:len(y_wm3)], y_wm3):.2f} dB")