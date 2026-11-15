import librosa, numpy as np
from PIL import Image
from utils import image_to_bits
from embed import embed
from extract import extract
from metrics import ber, nc
from chaos import encrypt
from attacks import ATTACKS

SR = 44100
y, _ = librosa.load("data/processed/Future.wav", sr=SR, mono=True)
wm_bits, shape = image_to_bits("watermark.png")
enc_bits = encrypt(wm_bits)
y_wm = embed(y, enc_bits, snr0=30.0)

print(f"{'攻击':<12} {'BER%':>8} {'NC':>8}")
print("-" * 30)
img, bits = extract(y_wm, len(wm_bits), shape)
print(f"{'无攻击':<10} {ber(wm_bits, bits):>8.2f} {nc(wm_bits*255, img):>8.4f}")

for i, (name, fn) in enumerate(ATTACKS.items()):
    y_atk = fn(y_wm, SR)
    img, bits = extract(y_atk, len(wm_bits), shape)
    Image.fromarray(img).save(f"data/attack_{i}_{name}.png")
    print(f"{name:<12} {ber(wm_bits, bits):>8.2f} {nc(wm_bits*255, img):>8.4f}")