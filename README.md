# SVD 自适应鲁棒音频水印系统

复现论文：*A novel SVD-based adaptive robust audio watermarking algorithm*（Multimedia Tools and Applications, 2024, 83: 69443–69465，DOI: 10.1007/s11042-024-18340-7）

本项目在 Python 下复现了基于奇异值分解（SVD）的自适应鲁棒音频水印算法，并对齐论文设置（10 s、44.1 kHz 单声道 16 bit、32×32 = 1024 bit 水印、Logistic 参数 y₀=0.78 / μ=3.5821656 / T=0.6、SNR₀ = 30）完成了 6 类真实音频 × 12 种攻击的实验；另包含 SNR₀ 权衡扫描、SDG/ODG 透明性评价，以及一项附加研究（低能量帧误码集中问题的发现、机理分析与 Δ 下限修复验证）。系统提供 Gradio Web 界面并部署于华为云。

## 功能特性

- 论文核心算法复现：三级 Haar DWT（CA3）+ 子采样 + 自适应量化步长 + 奇异值（向量 2-范数）差分嵌入 + Logistic 混沌 XOR 加密 + 盲提取
- 对齐论文实验：6 类真实录音（Dance / Folk / Pop / English / French / Spanish）× 12 种攻击，输出 BER 与 NC
- 多指标评价：SNR、BER、NC、3 人盲评 SDG、PEAQ 的 ODG（可选复现）
- SNR₀ 参数扫描（25～45）：透明性与鲁棒性权衡分析
- 附加研究：低能量帧 / 静音段水印失效的发现与帧能量分组验证，以及 Δ 下限（floor）修复方案

## 环境要求

- Python 3.12（或相近版本）
- FFmpeg 已安装并加入系统 PATH（MP3/AAC 攻击通过 FFmpeg 编解码）
- 安装依赖：`pip install -r requirements.txt`

## 数据准备（重要）

测试音频未包含在 Git 仓库中，请从百度网盘下载：

- 链接：https://pan.baidu.com/s/1YwOYoUn2_Oh944oW8NduDw
- 提取码：`3698`

解压后，请确认 **6 个 mp3 文件直接位于 `data/raw/` 目录下**（即路径为 `data/raw/dance.mp3` 这样的形式，不要多套一层子文件夹，否则 `preprocess.py` 读取不到）。随后运行 `python preprocess.py` 会自动生成 `data/processed/` 下的 10 s、44.1 kHz 单声道 wav。

`watermark.png` 已随仓库附带，无需运行 `make_watermark.py`（该脚本仅在需要重新绘制水印图时使用，Windows 下使用黑体字体）。

## 快速开始（按顺序）

```bash
pip install -r requirements.txt
python preprocess.py          # 1. 预处理 data/raw 音频到 data/processed（10s、44.1kHz、单声道）
python main.py                # 2. 冒烟测试：pop.wav 嵌入+盲提取，输出 SNR / BER / NC
python run_attacks.py         # 3. 全量实验：6 音频 × 12 攻击，结果在 results/ 与 results/summary.csv
python sweep_snr0.py          # 4. SNR₀ 扫描（25~45），输出平均 SNR / 平均 BER / 最大 BER
python bonus_experiment.py    # 5. 附加实验：1s 静音宿主在低/高能量帧上的误码与修复对比
python app.py                 # 6. Web 界面：浏览器打开 http://127.0.0.1:7860
```

### 复现仓库中的两份结果表

仓库 `results/` 中附带了两份已跑好的汇总结果，格式为 `BER/NC`：

- `summary_orig_snr30.csv`：论文原算法（`snr0=30.0`、无 floor）的结果，对应报告表 5；
- `summary_floor2.csv`：改进算法（`snr0=30.0, floor_ratio=2.0`）的结果，对应报告表 6。

若要复现改进算法表，把 `run_attacks.py` 中的嵌入调用改为：

```python
yw = embed(y, enc_bits, snr0=30.0, floor_ratio=2.0)
```

运行后得到的 `results/summary.csv` 即为改进算法结果（建议另存为 `summary_floor2.csv`，不要直接覆盖仓库自带的原算法结果）。

### 附加研究的诊断脚本

根目录的 `check_frames.py`、`check_floor.py`、`check_awgn.py` 分别对应报告 4.5 节的帧能量误码分组诊断、floor 参数扫描与 AWGN 强度核验。其原始输出文本存放在 `analysis/` 目录中，可直接运行这些脚本复现。

### ODG（PEAQ）可选复现说明

ODG 通过 ITU-R BS.1387 的 PEAQ 算法（McGill TSP Lab MATLAB 实现）离线计算。注意原版 PEAQ MATLAB 代码仅支持 48 kHz 采样率且要求参考/测试等长，需先把参考音频与含水印音频重采样至 48 kHz 后逐对输入，因此未包含在 Python 一键脚本内；报告表 4 已给出实测值。

## 项目结构

```javascript
├── app.py                 # Gradio Web 界面（嵌入 / 提取两个标签页）
├── main.py                # 单音频演示：嵌入 + 盲提取（默认 pop）
├── embed.py               # 嵌入算法（含 floor 下限与静音扰动改进，默认关闭）
├── extract.py             # 盲提取
├── chaos.py               # Logistic 混沌加解密
├── attacks.py             # 12 种攻击实现（参数对齐论文 4.3 节）
├── metrics.py             # SNR / BER / NC 计算
├── utils.py               # 图像与比特转换、音频保存
├── preprocess.py          # 音频预处理
├── make_watermark.py      # 可选：重新生成 watermark.png
├── watermark.png          # 32×32 二值水印图（「云」）
├── run_attacks.py         # 6 音频 × 12 攻击全量实验（默认原算法 SNR₀=30）
├── sweep_snr0.py          # SNR₀ 五档扫描（默认原算法）
├── bonus_experiment.py    # 静音段漏洞与修复实验（pop 宿主）
├── visualize.py           # 波形与提取水印可视化
├── check_frames.py        # 诊断：按帧能量分组的误码统计
├── check_floor.py         # 诊断：floor_ratio 参数扫描
├── check_awgn.py          # 诊断：AWGN 实际信噪比核验
├── analysis/              # 上述实验与诊断的原始输出文本
├── results/               # 结果图、含水印音频与汇总 CSV
├── requirements.txt
└── data/                  # 音频目录（raw 原始音频需自行下载放入）
```

## 实验结果摘要（SNR₀ = 30，6 类真实音频）

- 透明性：6 段音频嵌入 SNR 为 25.26～26.81 dB（均值 26.21 dB，均高于 IFPI 20 dB）；3 人盲评 SDG 均值 −1.61（30 档主观可察觉，SNR₀ 提至 45 档时 SDG 达 0）；PEAQ 的 ODG 均值为 −3.02，详见报告分析。
- 原算法鲁棒性：音乐类各攻击平均 BER ≤ 2.44%（最大单点 dance 回声 5.08%）；语音类在 AWGN / 重量化 / 回声下平均 BER 为 13.41% / 14.03% / 14.68%，french 的 AWGN（20.12%）和重量化（20.02%）略超 IFPI 20% 阈值；其余攻击大多 BER < 3%。
- 附加修复效果：帧能量诊断表明误码集中于低能量帧（如 english AWGN 下低能量帧误码 31.1%、高能量帧 0%）。启用 `floor_ratio=2.0` 后，6 音频 × 12 攻击全部 72 个 BER 均低于 20%（最大 french 重量化 18.55%），音乐类全部 ≤ 0.49%，嵌入 SNR 仅下降约 0.1～0.4 dB，盲听主观差异基本不变。

## 云服务演示

系统已部署至华为云 ECS（Ubuntu 22.04，验收期内持续运行）：**http://123.60.222.53:7860**

## 测试音频来源与版权说明

| 文件 | 原始曲名 / 节目 | 来源链接 | 授权 |
| --- | --- | --- | --- |
| dance.mp3 | Disco con Tutti（Kevin MacLeod） | https://incompetech.com/music/royalty-free/mp3-royaltyfree/Disco%20con%20Tutti.mp3 | CC-BY 4.0 |
| pop.mp3 | Life of Riley（Kevin MacLeod） | https://incompetech.com/music/royalty-free/mp3-royaltyfree/Life%20of%20Riley.mp3 | CC-BY 4.0 |
| folk.mp3 | Fireflies and Stardust（Kevin MacLeod） | https://incompetech.com/music/royalty-free/mp3-royaltyfree/Fireflies%20and%20Stardust.mp3 | CC-BY 4.0 |
| english.mp3 | Storynory《The Three Wishes》 | https://traffic.libsyn.com/secure/blogrelations/threewishes-16.mp3 | 公开免费播客 |
| french.mp3 | Podcast Français Facile《Les dents du tigre》 | https://www.podcastfrancaisfacile.com/wp-content/uploads/2017/03/dents-du-tigre-1_1.mp3 | 公开免费教学播客 |
| spanish.mp3 | Audiolibro《Artículos de costumbre》 | https://audio-libro.com/wp-content/uploads/2020/02/vidamadrid.mp3 | 公开免费有声书 |

网盘中的音频为原始录音截取的 30 s 片段（语音已跳过 20～40 s 片头以免录入开头人声介绍），`preprocess.py` 会自动截取前 10 s 转为 44.1 kHz 单声道 16 bit 用于实验。所有音频仅用于课程学习研究。