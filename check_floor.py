import numpy as np, librosa
from utils import image_to_bits
from embed import embed
from extract import extract
from metrics import ber, snr
from chaos import encrypt
from attacks import ATTACKS

wm_bits, shape = image_to_bits("watermark.png")
enc = encrypt(wm_bits)
sr = 44100
for name in ["english", "french"]:
    y, _ = librosa.load(f"data/processed/{name}.wav", sr=sr, mono=True)
    for atk in ["AWGN", "Echo", "Re-quantization"]:
        for fr in [0.0, 0.5, 1.0, 2.0, 4.0]:
            yw = embed(y, enc, snr0=30.0, floor_ratio=fr)
            ya = ATTACKS[atk](yw, sr)
            _, bits = extract(ya, len(wm_bits), shape)
            print(f"{name:<8} {atk:<16} floor={fr}  BER = {ber(wm_bits, bits):5.2f}%  "
                  f"嵌入SNR = {snr(y[:len(yw)], yw):5.2f} dB")