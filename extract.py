import numpy as np
import pywt
from embed import frame_audio
from utils import bits_to_image
from chaos import decrypt

def extract_frame(xi, wavelet="haar"):
    ca3 = pywt.wavedec(xi, wavelet, level=3)[0]
    lam1 = np.linalg.norm(ca3[0::2])
    lam2 = np.linalg.norm(ca3[1::2])
    return 1 if (lam1 - lam2) >= 0 else 0      # 比较大小盲提取

def extract(audio, n_bits, shape=(32, 32)):
    frames = frame_audio(audio, n_bits)
    bits = np.array([extract_frame(f) for f in frames], dtype=np.int8)
    bits = decrypt(bits)                        # 混沌解密
    return bits_to_image(bits, shape), bits