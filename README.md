# SVD 自适应鲁棒音频水印系统

复现论文：*A novel SVD-based adaptive robust audio watermarking algorithm*（Multimedia Tools and Applications, 2024, 83: 69443–69465，DOI: [10.1007/s11042-024-18340-7](https://doi.org/10.1007/s11042-024-18340-7)）

本项目在 Python 下复现了基于奇异值分解（SVD）的自适应鲁棒音频水印算法，并对齐论文设置（10 s、44.1 kHz 单声道 16 bit、32×32 = 1024 bit 水印、Logistic 参数 y₀=0.78 / μ=3.5821656 / T=0.6、SNR₀ = 30）完成了 6 类真实音频 × 12 种攻击的实验；另包含 SNR₀ 权衡扫描、SDG/ODG 不可感知性评价，以及一项附加研究（低能量帧误码集中问题的发现、机理分析与 Δ 下限修复验证）。系统提供 Gradio Web 界面并部署于华为云 ECS。

## 功能特性

- **论文核心算法复现**：三级 Haar DWT（取低频近似系数 CA3）+ 奇偶子采样 + 自适应量化步长（论文式 21）+ 奇异值（向量 2-范数）差分嵌入 + Logistic 混沌 XOR 加密 + 盲提取
- **对齐论文实验**：6 类真实音频（dance / folk / pop / english / french / spanish）× 12 种攻击，输出 BER 与 NC
- **多指标不可感知性评价**：SNR、3 人盲评 SDG、PEAQ 的 ODG（可选离线复现）
- **SNR₀ 参数扫描（25～45）**：客观 SNR / 平均 BER / 最大 BER 与主观 SDG 的权衡分析
- **附加研究**：低能量帧与静音段水印失效的发现、帧能量分组验证、判决阈值 0 与 1 的对照验证，以及 Δ 下限（floor_ratio）与静音帧确定性扰动修复方案

## 在线演示（华为云部署）

系统已部署至华为云 ECS（Ubuntu 22.04，验收期内持续运行）：**http://123.60.222.53:7860**

- **嵌入水印**标签页：上传音频、调节 SNR₀（滑块默认 30 dB，范围 30～55），输出含水印音频与嵌入后 SNR；
- **提取水印**标签页：上传含水印或受攻击音频，输出提取出的水印图及 BER、NC。

## 环境要求

- Python 3.12（或相近版本）
- **FFmpeg** 已安装并加入系统 PATH（MP3 / AAC 攻击通过 FFmpeg 调用 `libmp3lame` 与 `aac` 编码器实现）
- 安装 Python 依赖：

  ```bash
  pip install -r requirements.txt
  ```

## 数据准备（重要）

测试音频未包含在 Git 仓库中，请从百度网盘下载：

- 链接：https://pan.baidu.com/s/1YwOYoUn2_Oh944oW8NduDw
- 提取码：`3698`

下载解压后，请确认 **`dance.mp3`、`folk.mp3`、`pop.mp3`、`english.mp3`、`french.mp3`、`spanish.mp3` 这 6 个文件直接位于 `data/raw/` 目录下**（即路径形如 `data/raw/dance.mp3`，不要多套一层子文件夹，否则 `preprocess.py` 读取不到）。

随后运行 `python preprocess.py`，它会自动读取 `data/raw/` 下的音频，统一截取前 10 s、重采样为 44.1 kHz 单声道并以 16 bit（PCM_16）保存到 `data/processed/`（`preprocess.py` 支持 mp3 / wav / flac / m4a）。

`watermark.png` 已随仓库附带（汉字“云”的 32×32 二值图），直接运行实验即可，无需运行 `make_watermark.py`（该脚本仅在需要重新绘制水印图时使用，Windows 下使用黑体字体）。

## 快速开始（按顺序）

```bash
pip install -r requirements.txt
python preprocess.py          # 1. 预处理 data/raw 音频到 data/processed（10 s、44.1 kHz、单声道 16 bit）
python main.py                # 2. 冒烟测试：pop.wav 嵌入 + 盲提取，输出 SNR / BER / NC
python visualize.py           # 3. 可视化：原始/含水印/差值波形与提取水印图，保存至 data/visualization.png
python run_attacks.py         # 4. 全量实验：6 音频 × 12 攻击，结果在 results/ 与 results/summary.csv
python sweep_snr0.py          # 5. SNR₀ 扫描（25~45），终端输出平均 SNR / 平均 BER / 最大 BER（对应报告表 8）
python bonus_experiment.py    # 6. 附加实验：pop 前 1 s 置零宿主在低/高能量帧上的误码与修复对比（报告表 11）
python app.py                 # 7. Web 界面：浏览器打开 http://127.0.0.1:7860
```

> 小提示：即使先运行了 `bonus_experiment.py` 在 `data/processed/` 下生成了 `pop_silence.wav`，`run_attacks.py` 与 `sweep_snr0.py` 也会自动排除文件名含 `silence` 的音频，不会污染 6 音频主实验。

### 复现报告中的原算法与改进算法结果表

仓库 `results/` 中附带了两份已跑好的汇总结果（格式为 `BER/NC`）：

- `results/summary_orig_snr30.csv`：**论文原算法**（`snr0=30.0`、无 floor）的结果，对应报告 **表 4（BER）和表 5（NC）**；
- `results/summary_floor2.csv`：**改进算法**（`snr0=30.0, floor_ratio=2.0`）的结果，对应报告 **表 7**。

两种结果均可通过 `run_attacks.py` 复现（脚本运行结果统一写入 `results/summary.csv`，**不会覆盖**仓库自带的两份 CSV）：

1. **复现原算法（表 4 / 表 5）**：仓库自带的 `run_attacks.py` 默认即为原算法（`yw = embed(y, enc_bits, snr0=30.0)`，`floor_ratio` 默认 0），直接运行 `python run_attacks.py` 即可。
2. **复现改进算法（表 7）**：将 `run_attacks.py` 中的嵌入调用改为下面这行后重新运行：

   ```python
   yw = embed(y, enc_bits, snr0=30.0, floor_ratio=2.0)
   ```

   得到的 `results/summary.csv` 即为改进算法结果（也可另存备份，方便和 `summary_floor2.csv` 对照）。

> **关于数值可复现性的说明**：在相同运行环境下，除 AWGN 外的其余 11 种攻击（重采样、重量化、回声、幅度缩放、MP3/AAC 编解码，以及固定了随机种子 `seed=0` 的裁剪）均为确定性操作，重复运行可复现相同的 BER/NC；AWGN 攻击未固定随机种子（模拟真实随机噪声），因此每次运行中 **AWGN 单项的 BER/NC 以及汇总平均/最大 BER 会有小幅随机波动**，属正常现象，不影响整体趋势与阈值结论（例如改进算法 72 个测试点 BER 均低于 20%，最大为 french 重量化 18.55%）。本报告记录的原始单次运行结果已保存在 `results/` 目录的上述两份 CSV 中。

### 附加研究与诊断脚本

根目录下的诊断脚本可直接运行，对应报告各节的分析结论，其历史原始输出已存档在 `analysis/` 目录中供对照（涉及 AWGN 的行同样存在随机波动）：

| 脚本 | 作用与对应报告位置 | 存档输出 |
| --- | --- | --- |
| `check_frames.py` | 按原始宿主信号帧 RMS 能量中位数分组统计误码（报告 4.5 节） | `analysis/frames_energy.txt` |
| `check_floor.py` | 对 english / french 扫描 `floor_ratio ∈ {0, 0.5, 1.0, 2.0, 4.0}`（报告 4.5 节表 10） | `analysis/floor_sweep.txt` |
| `check_awgn.py` | 核验 AWGN（30 dB）攻击的实际信噪比 | `analysis/awgn_verify.txt` |
| `check_threshold.py` | 判决阈值 `d≥0`（本复现）与 `d≥1`（论文式 13）对照实验（报告 2.3 节） | `analysis/threshold_check.txt` |
| `bonus_experiment.py` | 静音段（pop 前 1 s 置零）低/高能量帧误码及 floor=0.5 修复对比（报告 4.5 节表 11） | `analysis/silence_bonus.txt` |

运行 `sweep_snr0.py` 与 `bonus_experiment.py` 即可得到报告表 8 和表 11 对应的数据（若想将终端打印保存为文本，可自行使用重定向 `python sweep_snr0.py > sweep_out.txt`）。

### ODG（PEAQ）与 SDG 盲听的可选复现说明

- **ODG（PEAQ）**：通过 ITU-R BS.1387 的 PEAQ 算法离线计算，本复现使用 McGill TSP Lab PEAQ Basic 的开源 MATLAB 实现（可参考开源仓库 `sungminlee114/PEAQ_matlab`，核心函数为 `PQevalAudio`）。注意原版 PEAQ MATLAB 代码仅支持 48 kHz 采样率且要求参考/测试信号等长，需先将参考音频与含水印音频重采样至 48 kHz 并截齐长度后逐对输入；且 `PQevalAudio.m` 内部使用相对路径，需在 MATLAB 中切换到其所在目录运行，因此未包含在 Python 一键脚本内。仓库附带的 `prepare_odg.py` 可自动生成 6 段原算法（SNR₀=30）的 48 kHz 参考/测试音频对（运行前请将脚本中的 `PEAQ_OUT` 修改为你本机保存生成文件的目录），实测 ODG 结果已在报告 **表 3** 给出。
- **SDG 盲听**：`make_listening.py` 可生成 6 类音频 SNR₀=30、pop/english 的 SNR₀ 扫描档位以及 floor=2.0 修复版的含水印音频样本；随后运行 `make_trials.py` 会自动配对原始音频、打乱顺序生成 A/B 盲听对及 `key.json` 答案文件，供主观 SDG 盲评使用。报告表 3 和表 8 已给出 3 人盲评平均结果。

## 项目结构

```text
├── app.py                 # Gradio Web 界面（嵌入水印 / 提取水印两个标签页，默认 SNR₀=30）
├── main.py                # 单音频冒烟演示：嵌入 + 盲提取（默认 pop.wav）
├── embed.py               # 嵌入算法（含 floor 下限与静音帧扰动改进，默认 floor_ratio=0 关闭）
├── extract.py             # 盲提取
├── chaos.py               # Logistic 混沌加解密（XOR）
├── attacks.py             # 12 种攻击实现（参数对齐论文 4.3 节）
├── metrics.py             # SNR / BER / NC 计算
├── utils.py               # 图像与比特转换、音频保存
├── preprocess.py          # 音频预处理（10 s、44.1 kHz、单声道、PCM_16）
├── make_watermark.py      # 可选：重新生成 watermark.png
├── watermark.png          # 32×32 二值水印图（“云”）
├── run_attacks.py         # 6 音频 × 12 攻击全量实验（默认原算法 SNR₀=30）
├── sweep_snr0.py          # SNR₀ 五档扫描（默认原算法）
├── bonus_experiment.py    # 静音段漏洞与修复实验（pop 前 1 s 置零宿主）
├── visualize.py           # 波形与提取水印可视化
├── check_frames.py        # 诊断：按帧能量分组的误码统计
├── check_floor.py         # 诊断：floor_ratio 参数扫描
├── check_awgn.py          # 诊断：AWGN 实际信噪比核验
├── check_threshold.py     # 诊断：判决阈值 0 与 1 对照实验
├── prepare_odg.py         # 可选：为 MATLAB PEAQ 准备 48 kHz 参考/测试音频对
├── make_listening.py      # 可选：生成 SDG 盲听含水印样本
├── make_trials.py         # 可选：生成 A/B 盲听试听对与 key.json
├── analysis/              # 诊断与附加实验的原始输出文本
├── results/               # 提取水印图 PNG 与两份汇总 CSV（运行后本地还会生成 wav 等文件）
├── requirements.txt       # Python 依赖清单
└── data/                  # 音频目录（raw 原始音频需自行下载放入）
```

## 实验结果摘要（SNR₀ = 30，6 类真实音频）

- **不可感知性**：6 段音频嵌入 SNR 为 25.26～26.81 dB（均值 26.21 dB，均高于 IFPI 20 dB）；3 人盲评 SDG 均值 −1.61（30 档部分音频主观可察觉，SNR₀ 提至 45 档时 SDG 为 0.00）；PEAQ Basic 的 ODG 均值为 −3.02（与主观 SDG 存在偏差，报告 4.1 节和第五章有专门讨论）。
- **原算法鲁棒性**：音乐类各攻击平均 BER 在 0.62%～2.44% 之间（最大单项为 dance 回声 BER 5.08%，NC 0.8597）；语音类在 AWGN / 重量化 / 回声下平均 BER 分别为 13.41% / 14.03% / 14.68%，其中 french 的 AWGN（20.12%）和重量化（20.02%）略微超出 IFPI 20% 阈值；folk 存在 1.86% 的无攻击基线 BER（源于全零/近零静音帧差分余量趋近于 0）；幅度缩放、重采样、裁剪与压缩编码攻击下总体 BER 很低。
- **附加修复效果**：帧能量分组诊断表明误码高度集中于低能量帧（如 english 在 AWGN 30 dB 下低能量帧误码 34.0%、高能量帧 0.0%；french 低能量帧 39.5%、高能量帧 0.2%）。启用 `floor_ratio=2.0` 后，6 音频 × 12 攻击全部 72 个测试点的 BER 均低于 20%（最大 french 重量化 18.55%），音乐类全部 BER ≤ 0.49%，folk 基线误码归零；代价是嵌入 SNR 略有下降（english / french 分别由 26.57 / 26.35 dB 降至 26.46 / 25.97 dB），且盲听显示 english SDG 保持 −1.67 不变、pop SDG 由 −1.33 变为 −2.33，体现了鲁棒性与主观透明性之间的权衡（详见报告 4.5 节与第五章）。

## 测试音频来源与版权说明

论文仅说明其音频“从互联网下载”（未公开具体样本），本复现自行从公开网络来源选取了论文要求的 6 个类别的音频：

| 文件 | 原始曲名 / 节目 | 来源链接 | 授权 / 性质 |
| --- | --- | --- | --- |
| dance.mp3 | Disco con Tutti（Kevin MacLeod） | https://incompetech.com/music/royalty-free/mp3-royaltyfree/Disco%20con%20Tutti.mp3 | CC-BY 4.0 |
| pop.mp3 | Life of Riley（Kevin MacLeod） | https://incompetech.com/music/royalty-free/mp3-royaltyfree/Life%20of%20Riley.mp3 | CC-BY 4.0 |
| folk.mp3 | Fireflies and Stardust（Kevin MacLeod） | https://incompetech.com/music/royalty-free/mp3-royaltyfree/Fireflies%20and%20Stardust.mp3 | CC-BY 4.0 |
| english.mp3 | Storynory《The Three Wishes》 | https://traffic.libsyn.com/secure/blogrelations/threewishes-16.mp3 | 公开免费播客 |
| french.mp3 | Podcast Français Facile《Les dents du tigre》 | https://www.podcastfrancaisfacile.com/wp-content/uploads/2017/03/dents-du-tigre-1_1.mp3 | 公开免费教学播客 |
| spanish.mp3 | Audiolibro《Artículos de costumbre》 | https://audio-libro.com/wp-content/uploads/2020/02/vidamadrid.mp3 | 公开免费有声书 |

所有音频仅用于课程学习与研究使用。
