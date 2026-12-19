import numpy as np, librosa, pywt
from utils import image_to_bits
from embed import embed, frame_audio
from chaos import encrypt
from attacks import ATTACKS

wm_bits, shape = image_to_bits("watermark.png")
enc = encrypt(wm_bits)
sr = 44100

def per_frame_rms(x, n=1024):
    return np.sqrt((frame_audio(x, n) ** 2).mean(axis=1))

def per_frame_bits(x, n=1024):
    out = []
    for f in frame_audio(x, n):
        ca3 = pywt.wavedec(f, "haar", level=3)[0]
        out.append(1 if np.linalg.norm(ca3[0::2]) >= np.linalg.norm(ca3[1::2]) else 0)
    return np.array(out)

def report(name, atk):
    y, _ = librosa.load(f"data/processed/{name}.wav", sr=sr, mono=True)
    yw = embed(y, enc, snr0=30.0)
    ya = yw if atk == "No attack" else ATTACKS[atk](yw, sr)
    e = per_frame_rms(y)
    err = (per_frame_bits(ya) != enc)
    med = np.median(e)
    print(f"{name:<9} {atk:<16} 低能量帧误码 = {err[e<=med].mean()*100:5.1f}%  "
          f"高能量帧误码 = {err[e>med].mean()*100:5.1f}%")

for atk in ["No attack", "AWGN", "Echo", "Re-quantization"]:
    report("english", atk)
for atk in ["No attack", "AWGN", "Echo", "Re-quantization"]:
    report("french", atk)
report("folk", "No attack")   # 顺手验证 folk 基线之谜