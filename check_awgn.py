import numpy as np, librosa
from utils import image_to_bits
from embed import embed
from attacks import ATTACKS
from chaos import encrypt

wm_bits, shape = image_to_bits("watermark.png")
y, _ = librosa.load("data/processed/pop.wav", sr=44100, mono=True)
yw = embed(y, encrypt(wm_bits), snr0=30.0)
ya = ATTACKS["AWGN"](yw, 44100)
print("measured AWGN SNR =", 10*np.log10(np.sum(yw**2)/np.sum((yw-ya)**2)), "dB")