import os
import librosa
import soundfile as sf

SRC, DST, SR, DUR = "data/raw", "data/processed", 44100, 10
os.makedirs(DST, exist_ok=True)
for f in sorted(os.listdir(SRC)):
    if not f.lower().endswith((".wav", ".mp3", ".flac", ".m4a")):
        continue
    y, _ = librosa.load(os.path.join(SRC, f), sr=SR, mono=True, duration=DUR)
    name = os.path.splitext(f)[0] + ".wav"
    sf.write(os.path.join(DST, name), y, SR, subtype="PCM_16")
    print("saved:", name, "samples =", len(y))