import json, random, shutil
from pathlib import Path

src = Path("listening_test")
dst = Path("listening_trials"); dst.mkdir(exist_ok=True)

# 找出所有含水印样本，配对各自的原始版
cands = [p for p in src.glob("*.wav") if not p.stem.endswith("_orig")]
pairs = []
for p in cands:
    name = p.stem.split("_snr")[0]            # pop_snr30_floor -> pop
    pairs.append((src / f"{name}_orig.wav", p, p.stem))

random.shuffle(pairs)                          # 打乱试听顺序
key = {}
for i, (orig, wm, stem) in enumerate(pairs, 1):
    shutil.copy(orig, dst / f"trial{i:02d}_A.wav")
    shutil.copy(wm,   dst / f"trial{i:02d}_B.wav")
    key[f"trial{i:02d}"] = stem

json.dump(key, open(dst / "key.json", "w"), ensure_ascii=False, indent=1)
print(f"共 {len(pairs)} 个试听对，已按打乱顺序放入 listening_trials/")