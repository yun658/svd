import numpy as np
import subprocess, tempfile, os
import soundfile as sf
from scipy import signal

def awgn(x, sr, snr_db=30):                        # 加性高斯白噪声
    npow = np.mean(x**2) / (10 ** (snr_db / 10))
    return x + np.random.normal(0, np.sqrt(npow), len(x))

def resample(x, sr):                               # 重采样：减半再还原
    y = signal.resample(x, len(x) // 2)
    return signal.resample(y, len(x))

def requantize(x, sr):                             # 重量化：16bit→8bit→16bit
    return np.round(x * 127.0) / 127.0

def amplitude_scale(x, sr, factor):                # 幅度缩放
    return x * factor

def echo(x, sr, delay=0.5, gain=0.2):            # 回声：0.5s 延迟、20% 幅度
    d = int(sr * delay)
    y = x.copy()
    y[d:] += gain * x[:-d]
    return y

def _codec(x, sr, fmt, bitrate):                 # 有损压缩公共函数
    with tempfile.TemporaryDirectory() as td:
        w = os.path.join(td, "in.wav")
        c = os.path.join(td, "out." + fmt)
        sf.write(w, x, sr, subtype="PCM_16")
        codec = "libmp3lame" if fmt == "mp3" else "aac"
        subprocess.run(["ffmpeg", "-y", "-i", w, "-codec:a", codec, "-b:a", bitrate, c],
                       check=True, capture_output=True)
        subprocess.run(["ffmpeg", "-y", "-i", c, w], check=True, capture_output=True)
        y, _ = sf.read(w, dtype="float64")
        return y[: len(x)]

def mp3(x, sr, bitrate="128k"):
    return _codec(x, sr, "mp3", bitrate)

def aac(x, sr, bitrate="128k"):
    return _codec(x, sr, "m4a", bitrate)

def crop(x, sr, ratio=0.1, seed=0):                # 随机裁剪（置零一段）
    rng = np.random.default_rng(seed)
    n = int(len(x) * ratio)
    s = rng.integers(0, len(x) - n)
    y = x.copy()
    y[s:s + n] = 0
    return y

ATTACKS = {
    "AWGN(30dB)":   lambda x, sr: awgn(x, sr, 30),
    "重采样":        resample,
    "重量化":        requantize,
    "缩放+10%":     lambda x, sr: amplitude_scale(x, sr, 1.1),
    "缩放-10%":     lambda x, sr: amplitude_scale(x, sr, 0.9),
    "回声":          echo,
    "MP3(128k)":    lambda x, sr: mp3(x, sr, "128k"),
    "MP3(64k)":     lambda x, sr: mp3(x, sr, "64k"),
    "AAC(128k)":    aac,
    "裁剪(10%)":    crop,
}