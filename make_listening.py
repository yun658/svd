import numpy as np, librosa, shutil
from pathlib import Path
from utils import image_to_bits, save_wav
from embed import embed
from chaos import encrypt

wm_bits, shape = image_to_bits("watermark.png")
enc = encrypt(wm_bits)
sr = 44100
out = Path("listening_test"); out.mkdir(exist_ok=True)

names = ["dance", "folk", "pop", "Future", "english", "french", "spanish"]

# 第一层：7 段音频，SNR0=30（原算法，对齐论文）
for n in names:
    y, _ = librosa.load(f"data/processed/{n}.wav", sr=sr, mono=True)
    save_wav(out / f"{n}_snr30.wav", embed(y, enc, snr0=30.0))

# 第二层：pop / english 扫其余 4 档
for n in ["pop", "english"]:
    y, _ = librosa.load(f"data/processed/{n}.wav", sr=sr, mono=True)
    for s in [25, 35, 40, 45]:
        save_wav(out / f"{n}_snr{s}.wav", embed(y, enc, snr0=float(s)))

# 可选但推荐：修复版（floor=2.0）样本，验证"修复不引入可闻失真"
for n in ["pop", "english"]:
    y, _ = librosa.load(f"data/processed/{n}.wav", sr=sr, mono=True)
    save_wav(out / f"{n}_snr30_floor.wav", embed(y, enc, snr0=30.0, floor_ratio=2.0))

# 原始版对照
for n in names:
    shutil.copy(f"data/processed/{n}.wav", out / f"{n}_orig.wav")

print("done:", len(list(out.glob("*.wav"))), "files")