# 《Cryogenic》片段测试

**简体中文** · [English](README.en.md)　｜　[首页](../../README.md) · [项目](../README.md) · [Skill](../../skills/README.md) · [下载](../../downloads/README.md)

**制作工具**　Python / C++ / After Effects<br>
关联 Skill · [冰晶动态设计](../../skills/ice-motion-design/SKILL.md)

[![Cryogenic · 冰晶、蝶翼与标题字](Covers/Cryogenic_16x9.jpg)](Covers/Cryogenic_16x9.png)

瞳孔、蝶翼、晶面和表盘依次接住开场的四个重音。画面切到水下，圆环从人物身后退开。霜纹沿着标题笔画生长，最后一只冰蝶从手心飞走。

这段音乐短片使用 Camellia feat. Petra Gurin 的《Cryogenic》。13 个分镜中有 12 处单帧变化，包含快速运动与短促闪光。Python 和 C++ 负责排版、三维和最终合成。After Effects 运镜台可以调整主要镜头与文字锚点。

[发布说明](https://github.com/novahanser/ai-motion-creation/releases/tag/cryogenic-v14) · [带声成片](output/Control/film.mp4) · [按镜头修改](docs/editing.md) · [AE 运镜台](output/Control/README.md) · [冰晶动态设计 Skill](../../skills/ice-motion-design/SKILL.md)

## 下载与文件

| 文件或目录 | 获取位置 | 内容与用途 | 使用注意 |
| --- | --- | --- | --- |
| [完整工程 ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/cryogenic-v14/Cryogenic-V14-Source.zip) | Release 附件 | 完整工程 · 成片、图版、源码、分镜、AE 控制脚本、封面与 Skill | 完整解压，保留目录结构 |
| [带声成片 MP4](https://github.com/novahanser/ai-motion-creation/releases/download/cryogenic-v14/Cryogenic-V14.mp4) | Release 附件 | 带声成片 · 29.133 秒，1920 × 1080、30 fps | 已调色，含 AAC 双声道音轨 |
| [双比例封面 ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/cryogenic-v14/Cryogenic-V14-Covers.zip) | Release 附件 | 16∶9 和 4∶3 两款封面，各含原尺寸 PNG 与 JPEG 预览 | 两版分别构图 |
| [ice-motion-design.zip](https://github.com/novahanser/ai-motion-creation/releases/download/cryogenic-v14/ice-motion-design.zip) | Release 附件 | 独立 Skill · 六套运动控制器、离线曲线页与五套 LUT | 工程包已包含，可单独安装 |
| [SHA256SUMS.txt](https://github.com/novahanser/ai-motion-creation/releases/download/cryogenic-v14/SHA256SUMS.txt) | Release 附件 | 核对以上四个附件的 SHA-256 | 解压前校验 |

只看成片可直接下载 MP4。要编辑工程，请下载上表中的**完整工程 ZIP**，把所有文件解压到同一目录。GitHub 自动提供的 “Source code” 是整个仓库的快照。已克隆仓库时，可直接从本目录开始。

| 时间与格式 | 定剪 |
| --- | --- |
| 画面 | 1920 × 1080 · 30 fps · F0–873 · H.264 · BT.709 |
| 声音 | AAC · 48 kHz · 双声道。工程使用已对齐的片段，不需要原曲全长录音。 |
| 时间换算 | 原曲约 01:07.867 至 01:37.000 前。内部帧号等于成片帧号加 26。 |

## 打开与检查

| 想做什么 | 入口 |
| --- | --- |
| 调运镜 | 在 AE 中运行 [Control.jsx](output/Control/Control.jsx)，按[操作说明](output/Control/README.md)开启相应预合成。默认播放带声参考。 |
| 拆分人物 | [4 份分层 PSD 和 38 个透明分件](output/Cels/Parts/)的裁切、轴心与尺寸见 [positions.json](output/Cels/Parts/positions.json)。合并图在 [art/layers](art/layers/)。 |
| 修改画面 | 从 [film.py](src/film.py) 进入完整合成，按[编辑与核验说明](docs/editing.md)调整文字、圆环和霜纹。 |
| 检查节奏 | 对照[镜头表](edit/Cryogenic.csv)、[切点](Diagnostics/cuts.json)、[字组轨迹](Diagnostics/motion14.csv)和[横窗轨迹](Diagnostics/eye14.csv)。 |
| 调色 | [五套 33³ LUT](output/Looks/) 适用于 BT.709 显示空间的未调色底图。请勿叠加到成片上。 |
| 复用运镜 | 在本机打开[离线曲线页](../../skills/ice-motion-design/curves.html)，按 [Skill 说明](../../skills/ice-motion-design/SKILL.md)导出 CSV 或 JSX。 |

## 最短复现路径

在本目录执行。校验需要 Python、FFmpeg、ffprobe 和 Node.js 18 或更新版本。Windows 命令见[编辑与核验](docs/editing.md)。AE 运镜台已通过 Node.js 模拟测试，尚未在 AE 实机验证。

```bash
bash release.sh check
```

要抽帧或重渲染，建议在可写的 Linux 目录使用 Python 3.12、g++ 和带 libx264 的 FFmpeg。先按[环境说明](docs/editing.md)准备系统字体和依赖，再在虚拟环境执行以下命令。

```bash
python3 -m pip install -r requirements.txt
bash release.sh samples 135 207 259 532 --width 960
WORKERS=3 bash release.sh master
```

抽帧写到 `output/Samples/`，重建成片写到 `output/film.mp4`。请保留 [output/Control/film.mp4](output/Control/film.mp4)，封装时会从中复制已对齐的音轨。

## 两款封面

[16∶9 · 3840 × 2160](Covers/Cryogenic_16x9.png) · [4∶3 · 2880 × 2160](Covers/Cryogenic_4x3.png) · [紧凑版预览](Covers/Cryogenic_4x3.jpg) · [封面排版脚本](scripts/sleeves.py)

## 署名与使用

音乐为 Camellia feat. Petra Gurin《Cryogenic》。原创部分沿用[仓库非商业许可](../../LICENSE.md)。音乐和第三方字体等权利分别保留。自绘标题字见 [Cut Glass Display](art/fonts/CutGlass/字形说明.txt)。字体许可随 [Bodoni Moda](art/fonts/OFL.txt)、[Poppins](art/fonts/Poppins/OFL.txt) 和 [Source Han Serif](art/fonts/SourceHan/LICENSE.txt) 提供。
