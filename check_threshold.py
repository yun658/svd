import numpy as np, librosa, pywt
from utils import image_to_bits
from embed import embed, frame_audio
from attacks import awgn
from chaos import encrypt, decrypt
from metrics import ber

wm_bits, _ = image_to_bits("watermark.png")
enc = encrypt(wm_bits)
sr = 44100

def extract_thr(x, thr):
    out = []
    for f in frame_audio(x, len(wm_bits)):
        ca3 = pywt.wavedec(f, "haar", level=3)[0]
        l1, l2 = np.linalg.norm(ca3[0::2]), np.linalg.norm(ca3[1::2])
        out.append(1 if (l1 - l2) >= thr else 0)
    return decrypt(np.array(out, dtype=np.int8))

print(f"{'音频':<8} {'无攻击 thr=0':>12} {'无攻击 thr=1':>12} {'AWGN thr=0':>11} {'AWGN thr=1':>11} {'典型|d|':>10}")
for name in ["dance", "folk", "pop", "english", "french", "spanish"]:
    y, _ = librosa.load(f"data/processed/{name}.wav", sr=sr, mono=True)
    yw = embed(y, enc, snr0=30.0)
    ya = awgn(yw, sr, 30)
    d_abs = []
    for f in frame_audio(yw, len(wm_bits)):
        ca3 = pywt.wavedec(f, "haar", level=3)[0]
        d_abs.append(abs(np.linalg.norm(ca3[0::2]) - np.linalg.norm(ca3[1::2])))
    print(f"{name:<8} {ber(wm_bits, extract_thr(yw,0)):10.2f}% {ber(wm_bits, extract_thr(yw,1)):10.2f}% "
          f"{ber(wm_bits, extract_thr(ya,0)):9.2f}% {ber(wm_bits, extract_thr(ya,1)):9.2f}% {np.median(d_abs):10.3f}")