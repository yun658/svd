import librosa, soundfile as sf
from pathlib import Path
from utils import image_to_bits
from embed import embed
from chaos import encrypt
from metrics import snr

# 改成你解压后 PQevalAudio 文件夹里的 odg_data 路径
PEAQ_OUT = Path(r"D:\PEAQ\PEAQ_matlab-main\PQevalAudio\odg_data")
PEAQ_OUT.mkdir(parents=True, exist_ok=True)

wm_bits, _ = image_to_bits("watermark.png")
enc = encrypt(wm_bits)
sr = 44100

for name in ["dance", "folk", "pop", "english", "french", "spanish"]:
    y, _ = librosa.load(f"data/processed/{name}.wav", sr=sr, mono=True)
    yw = embed(y, enc, snr0=30.0)              # 原算法（floor 默认 0），与报告主实验一致
    n = len(yw)                                # 425984，与原 10 s 对齐截取
    ref48 = librosa.resample(y[:n], orig_sr=sr, target_sr=48000)
    tes48 = librosa.resample(yw, orig_sr=sr, target_sr=48000)
    m = min(len(ref48), len(tes48))
    sf.write(PEAQ_OUT / f"ref_{name}.wav",  ref48[:m], 48000, subtype="PCM_16")
    sf.write(PEAQ_OUT / f"test_{name}.wav", tes48[:m], 48000, subtype="PCM_16")
    print(f"{name:<8} 嵌入SNR = {snr(y[:n], yw):5.2f} dB   48k样本数 = {m}")
print("saved to", PEAQ_OUT)