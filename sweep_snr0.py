import numpy as np
import librosa
from pathlib import Path
from utils import image_to_bits
from embed import embed
from extract import extract
from metrics import ber, snr
from chaos import encrypt
from attacks import ATTACKS

wm_bits, shape = image_to_bits("watermark.png")
enc = encrypt(wm_bits)
sr = 44100
files = [f for f in sorted(Path("data/processed").glob("*.wav"))
         if "silence" not in f.name and "future" not in f.name.lower()]

print(f"{'SNR0':>6} {'平均SNR(dB)':>12} {'平均BER%':>10} {'最大BER%':>10}")
for snr0 in [25, 30, 35, 40, 45]:
    snrs, bers = [], []
    for f in files:
        y, _ = librosa.load(f, sr=sr, mono=True)
        yw = embed(y, enc, snr0=float(snr0))
        snrs.append(snr(y[:len(yw)], yw))
        for _, fn in ATTACKS.items():
            _, bits = extract(fn(yw, sr), len(wm_bits), shape)
            bers.append(ber(wm_bits, bits))
    print(f"{snr0:>6} {np.mean(snrs):>12.2f} {np.mean(bers):>10.2f} {np.max(bers):>10.2f}")