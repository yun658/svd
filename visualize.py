import numpy as np
import librosa
import matplotlib.pyplot as plt
from PIL import Image
from utils import image_to_bits, save_wav
from embed import embed
from extract import extract
from metrics import ber
from chaos import encrypt

sr = 44100
y, _ = librosa.load("data/processed/pop.wav", sr=sr, mono=True)
bits, shape = image_to_bits("watermark.png")
yw = embed(y, encrypt(bits), snr0=30.0)
save_wav("data/pop_watermarked.wav", yw, sr)

img, ext_bits = extract(yw, len(bits), shape)
Image.fromarray(img).save("data/pop_extracted.png")
b = ber(bits, ext_bits)

n = min(len(y), len(yw))
t = np.arange(n) / sr
d = (yw[:n] - y[:n]) * 10

fig, axes = plt.subplots(2, 2, figsize=(12, 8))
axes[0, 0].plot(t, y[:n], lw=0.3)
axes[0, 0].set_title("Original audio")
axes[0, 1].plot(t, yw[:n], lw=0.3, color="darkorange")
axes[0, 1].set_title("Watermarked audio")
axes[1, 0].plot(t, d, lw=0.3, color="green")
axes[1, 0].set_title("Difference (x10)")
axes[1, 1].imshow(img, cmap="gray")
axes[1, 1].set_title(f"Extracted watermark (BER={b:.2f}%)")
axes[1, 1].axis("off")
for ax in axes.flat[:3]:
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Amplitude")
plt.tight_layout()
plt.savefig("data/visualization.png", dpi=150)
print("saved: data/visualization.png")