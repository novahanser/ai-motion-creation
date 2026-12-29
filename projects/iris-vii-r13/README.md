# 《magical, very magical world》片段测试

**简体中文** · [English](README.en.md)　｜　[首页](../../README.md) · [项目](../README.md) · [Skill](../../skills/README.md) · [下载](../../downloads/README.md)

**制作工具**　Python / OpenGL<br>
关联 Skill · [构成拼贴](../../skills/design-constructed-collage/SKILL.md) · [图形动效](../../skills/compose-graphic-motion/SKILL.md) · [音乐分镜](../../skills/direct-rhythm-pv/SKILL.md)

[![星を配る日 · 花眼、燕子与十二枚投递印记](covers/IRIS-VII-R13-16x9.jpg)](covers/IRIS-VII-R13-16x9.jpg)

一只纸鹤从掌心飞走。手留在空中，镜头先离开。最后，折角、花心和题签在相邻三帧依次达到入场速度峰值，红心一直留到金环翻面。

这段非官方动画测试使用かめりあ《magical, very magical world》02:42–03:21 的乐段编排画面。Python 负责分镜、排字和运动，OpenGL 着色器将插画图版、遮罩和印刷效果合成画面。片中有高速运动和短促明暗变化。

[发布说明](https://github.com/novahanser/ai-motion-creation/releases/tag/iris-vii-r13) · [按镜头修改](docs/editing.md) · [两款封面](docs/covers.md) · [核验记录](docs/verification.md)

## 下载与文件

| 文件或目录 | 获取位置 | 内容与用途 | 使用注意 |
| --- | --- | --- | --- |
| [完整工程 ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/iris-vii-r13/IRIS-VII-R13-Source.zip) | Release 附件 | 可编辑工程 · 源码、图版、遮罩、时间表、三份 Skill 和离线对照页 | 完整解压，保留目录结构 |
| [无声成片 MP4](https://github.com/novahanser/ai-motion-creation/releases/download/iris-vii-r13/IRIS-VII-R13-silent.mp4) | Release 附件 | 无声成片 · 38.7 秒，1920 × 1080、30 fps | 无音轨 |
| [双比例封面 ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/iris-vii-r13/IRIS-VII-R13-Covers.zip) | Release 附件 | 双比例封面 · 16∶9 和 4∶3 两种版面 | 每版含全尺寸 PNG 和 JPEG 预览 |
| [三份制作 Skill 合集 ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/iris-vii-r13/IRIS-VII-R13-Skills.zip) | Release 附件 | 三份制作 Skill · 平面拼贴、图形动效与音乐分镜 | 可分别安装，工程包已包含 |
| [SHA256SUMS.txt](https://github.com/novahanser/ai-motion-creation/releases/download/iris-vii-r13/SHA256SUMS.txt) | Release 附件 | 校验表 · 核对以上四个附件的 SHA-256 | 解压前校验 |

离线编辑请完整解压 上表中的**完整工程 ZIP**。渲染需要的图版和数据都在包内。GitHub 自动提供的 “Source code” 是仓库快照。需要带声预览时，请在本机配回自己有权使用的音乐。

| 时间与格式 | 定剪 |
| --- | --- |
| 设计时间 | 30 fps · F0–1169 · 原曲 02:42.000 至 03:21.000 前 |
| 放映时间 | 38.700 秒 · 1920 × 1080 · 1161 帧 · H.264 目标 9 Mbps |
| 剪头 | F9 成为放映 P0，原曲 02:42.300。P1055 对应 F1064 |
| 声音 | 默认纯画面。另备本地音频后可一次配回剪头、增益与尾部淡出 |

## 打开与检查

解压后用浏览器打开[离线入场对照](docs/entry.html)。上栏为定剪，下栏为同镜快入试样。点 F1064 看红心的 68 px 位置差，再从 F1092 步进到 F1093 看金环如何接手。也可单独播放 [2.4 秒无声对照片](docs/entry-silent.mp4)。

| 想做什么 | 入口 |
| --- | --- |
| 调运镜、跟随与声音段落 | [direct-rhythm-pv](../../skills/direct-rhythm-pv/SKILL.md) · [复算两次入场](../../skills/direct-rhythm-pv/guides/compare-entry.md) |
| 调整构图、遮挡与快慢层 | [compose-graphic-motion](../../skills/compose-graphic-motion/SKILL.md) · [托举与交接](../../skills/compose-graphic-motion/guides/entry-and-release.md) |
| 设计图形与多比例静帧 | [design-constructed-collage](../../skills/design-constructed-collage/SKILL.md) · [从片尾到封面](../../skills/design-constructed-collage/guides/cover-reflow.md) |

每份 Skill 都可独立使用。将完整目录放入工具的技能目录，保留同级的 `guides`、`scripts` 和已有的 `agents` 文件夹。

## 最短复现路径

在本页所在的工程目录用 PowerShell 执行以下命令。文件校验与入场测速自检只使用 Python 3.11 或更新版本的标准库。

```powershell
python tools/check_release.py --strict
$build = (Get-Item -Path "./project/make*.py").FullName
python $build verify
python -I ../../skills/direct-rhythm-pv/scripts/compare_entry.py --selftest
```

渲染在 Windows x64、CPython 3.13、OpenGL 4.1 上验证。以下 PowerShell 命令将环境和产物放在工程目录之外。完整母版与复核建议预留 6 GB。先看关键帧，再决定是否生成整片。

```powershell
py -3.13 -m venv ../iris-env
$py = "../iris-env/Scripts/python.exe"
$build = (Get-Item -Path "./project/make*.py").FullName
$dest = "../iris-output"
& $py -m pip install -r project/requirements-studio.txt
& $py $build stills --dest $dest --frames 808,884,1055,1064,1092,1093,1169
& $py $build preview --dest $dest
& $py $build all --dest $dest
```

上面的命令将文件写入 `../iris-output/`。无声定剪的文件名以 `IRIS` 开头，预览为 `preview.mp4`。修改 `$dest` 可更换输出目录。已有无声成片时，可以直接配回自己的音乐，无需重渲画面。

若使用下载的无声成片，把下方第一行换成 `$film = "../film.mp4"`，路径按实际文件位置填写。

```powershell
$film = (Get-Item -Path "$dest/IRIS*[0-9].mp4").FullName
& $py $build dub --video $film --music "../song.flac" --dest $dest
```

完整歌曲默认从 162 秒取 39 秒。自备 39 秒片段请追加 `--offset 0`。输出文件名以 `_local.mp4` 结尾。配音时视频流直接复制。详见 [时间与声音](docs/editing.md)、[复验记录](docs/verification.md) 和 [使用说明](NOTICE.md)。

## 片尾印版

[16∶9](covers/IRIS-VII-R13-16x9.jpg) · [4∶3](covers/IRIS-VII-R13-4x3.jpg) · [版面参数与重印](docs/covers.md)

```powershell
$covers = (Get-Item -Path "./project/covers*.py").FullName
& $py $covers --height 2160 --scale 2 --out "../iris-output/covers"
```

宽幅与紧凑版分别输出 3840 × 2160 和 2880 × 2160 PNG。两种版面分别设定弧线、刻度、邮戳和标题基线。

## 署名与使用

[音乐与图版说明](NOTICE.md) · [使用许可](../../LICENSE.md)。适用的原创部分沿用仓库非商业许可，音乐、字体等第三方内容的权利单独保留。
