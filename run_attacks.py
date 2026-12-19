import numpy as np
import librosa
from pathlib import Path
from PIL import Image
from utils import image_to_bits, save_wav
from embed import embed
from extract import extract
from metrics import ber, nc
from chaos import encrypt
from attacks import ATTACKS

wm_bits, shape = image_to_bits("watermark.png")
enc_bits = encrypt(wm_bits)
sr = 44100

out = Path("results")
out.mkdir(exist_ok=True)

files = [f for f in sorted(Path("data/processed").glob("*.wav"))
         if "silence" not in f.name and "future" not in f.name.lower()]

summary = {}
for f in files:
    print(f"\n===== {f.name} =====")
    y, _ = librosa.load(f, sr=sr, mono=True)
    yw = embed(y, enc_bits, snr0=30.0)
    save_wav(out / f"{f.stem}_watermarked.wav", yw)
    img, bits = extract(yw, len(wm_bits), shape)
    Image.fromarray(img).save(out / f"{f.stem}_extracted.png")
    b0, n0 = ber(wm_bits, bits), nc(wm_bits * 255, img)
    print(f"{'No attack':<20} BER = {b0:6.2f}%  NC = {n0:.4f}")
    summary.setdefault("No attack", {})[f.stem] = (b0, n0)
    for name, fn in ATTACKS.items():
        ya = fn(yw, sr)
        img2, bits2 = extract(ya, len(wm_bits), shape)
        b, n = ber(wm_bits, bits2), nc(wm_bits * 255, img2)
        tag = name.replace(" ", "_").replace("%", "").replace("+", "p").replace("-", "m")
        Image.fromarray(img2).save(out / f"{f.stem}_atk_{tag}.png")
        print(f"{name:<20} BER = {b:6.2f}%  NC = {n:.4f}")
        summary.setdefault(name, {})[f.stem] = (b, n)

# 汇总表（攻击 x 音频）
names = [f.stem for f in files]
print("\n\n========== 汇总表（BER% / NC） ==========")
header = "Attack".ljust(20) + "".join(n[:10].ljust(22) for n in names)
print(header)
for atk, row in summary.items():
    cells = []
    for n in names:
        b, v = row.get(n, (float("nan"),) * 2)
        cells.append(f"{b:5.2f}/{v:.4f}".ljust(22))
    print(atk.ljust(20) + "".join(cells))

import csv
with open(out / "summary.csv", "w", newline="") as fp:
    w = csv.writer(fp)
    w.writerow(["Attack"] + names)
    for atk, row in summary.items():
        w.writerow([atk] + [f"{row[n][0]:.2f}/{row[n][1]:.4f}" for n in names])
print("\nsaved: results/summary.csv")