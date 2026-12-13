import librosa
from PIL import Image
from utils import image_to_bits, save_wav
from embed import embed
from extract import extract
from metrics import snr, ber, nc
from chaos import encrypt

SR = 44100
y, _ = librosa.load("data/processed/Future.wav", sr=SR, mono=True)
wm_bits, shape = image_to_bits("watermark.png")
enc_bits = encrypt(wm_bits)                  # 加密后再嵌入

y_wm = embed(y, enc_bits, snr0=40.0)
save_wav("data/Future_watermarked.wav", y_wm, SR)

ext_img, ext_bits = extract(y_wm, len(wm_bits), shape)
Image.fromarray(ext_img).save("data/Future_extracted.png")

print(f"SNR = {snr(y[:len(y_wm)], y_wm):.2f} dB")
print(f"BER = {ber(wm_bits, ext_bits):.2f} %")
print(f"NC  = {nc((wm_bits*255).astype(float), ext_img):.4f}")