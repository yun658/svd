import numpy as np
from PIL import Image

def image_to_bits(path):
    img = np.array(Image.open(path).convert("L"))
    return (img > 127).astype(np.int8).ravel(), img.shape

def bits_to_image(bits, shape):
    return (np.asarray(bits).reshape(shape) * 255).astype(np.uint8)

def save_wav(path, y, sr=44100):
    import soundfile as sf
    sf.write(path, np.clip(y, -1.0, 1.0), sr, subtype="PCM_16")