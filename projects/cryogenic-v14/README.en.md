# Cryogenic · Music video excerpt

[简体中文](README.md) · **English**　｜　[Home](../../README.en.md) · [Projects](../README.en.md) · [Skills](../../skills/README.en.md) · [Downloads](../../downloads/README.en.md)

**Tools**　Python / C++ / After Effects<br>
Related skill · [Ice motion design](../../skills/ice-motion-design/SKILL.md)

[![Cryogenic cover with crystal forms, wings and display lettering](Covers/Cryogenic_16x9.jpg)](Covers/Cryogenic_16x9.png)

An iris, a pair of wings, a crystal facet and a dial mark the four opening accents. Underwater, rings pass behind the figure. Frost grows across the lettering before an ice butterfly leaves an open palm.

This study sets 13 shots to “Cryogenic” by Camellia feat. Petra Gurin. It includes fast motion and 12 single-frame accents with brief flashes. Python and C++ handle typography, 3D rendering and the final composite. The After Effects rig exposes selected camera moves and type anchors.

[Release notes](https://github.com/novahanser/ai-motion-creation/releases/tag/cryogenic-v14) · [Film with audio](output/Control/film.mp4) · [Editing guide in Chinese](docs/editing.md) · [AE controls in Chinese](output/Control/README.md) · [Ice motion skill](../../skills/ice-motion-design/SKILL.md)

## Downloads and files

| File or folder | Location | Contents and use | Notes |
| --- | --- | --- | --- |
| [Complete project ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/cryogenic-v14/Cryogenic-V14-Source.zip) | Release asset | Complete project with the film, artwork, source, shot list, AE rig, covers and skill | Extract the entire folder and keep its structure |
| [Film with audio (MP4)](https://github.com/novahanser/ai-motion-creation/releases/download/cryogenic-v14/Cryogenic-V14.mp4) | Release asset | Film with audio · 29.133 seconds, 1920 × 1080 at 30 fps | Graded picture with stereo AAC |
| [Cover art ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/cryogenic-v14/Cryogenic-V14-Covers.zip) | Release asset | 16∶9 and 4∶3 covers, each with a full-size PNG and JPEG preview | Each layout has its own composition |
| [ice-motion-design.zip](https://github.com/novahanser/ai-motion-creation/releases/download/cryogenic-v14/ice-motion-design.zip) | Release asset | Standalone skill with six motion rigs, an offline viewer and five LUTs | Also in the project bundle |
| [SHA256SUMS.txt](https://github.com/novahanser/ai-motion-creation/releases/download/cryogenic-v14/SHA256SUMS.txt) | Release asset | SHA-256 checksums for the four files above | Verify before extracting |

For playback, download the MP4. To edit the film, download the **Complete project ZIP** and extract the entire folder. GitHub’s “Source code” downloads are snapshots of the entire repository. In a clone, start in this directory.

| Timing and format | Final cut |
| --- | --- |
| Picture | 1920 × 1080 · 30 fps · F0–873 · H.264 · BT.709 |
| Sound | AAC · 48 kHz · stereo. The included excerpt supplies the audio for a rebuild. |
| Frame mapping | The excerpt starts at about 01:07.867 in the track and ends just before 01:37.000. Add 26 to a playback frame to get its internal frame number. |

## Open and check

| Task | Where to start |
| --- | --- |
| Edit a camera move | In After Effects, choose File > Scripts > Run Script File and select [Control.jsx](output/Control/Control.jsx). The master opens on the reference film. Enable the C05, C06, C08–09 or C10 layers, or open C03 and C04 separately. XY controls position and Z controls scale. |
| Edit the figure | [Four layered PSDs and 38 transparent parts](output/Cels/Parts/) use the crops, pivots and sizes in [positions.json](output/Cels/Parts/positions.json). Export merged artwork at its original size to [art/layers](art/layers/). |
| Change the composite | Start in [film.py](src/film.py) for 3D, optical effects and type. The AE rig uses approximate blur and a reference film for comparison. |
| Check timing | Compare the [shot list](edit/Cryogenic.csv), [cuts](Diagnostics/cuts.json), [type tracks](Diagnostics/motion14.csv) and [window tracks](Diagnostics/eye14.csv). |
| Grade a shot | Apply the [five 33³ LUTs](output/Looks/) to ungraded BT.709 display images. The included film is already graded. |
| Reuse a move | Open the [offline curve viewer](../../skills/ice-motion-design/curves.html) locally. Follow the [skill guide](../../skills/ice-motion-design/SKILL.md) to export CSV or JSX. |

## Reproduce

Run in this directory with Python, FFmpeg, ffprobe and Node.js 18 or later. The checks cover the artwork, timing, encoded media and a Node.js simulation of the AE host. The rig has not been tested in After Effects itself.

```bash
bash release.sh check
```

For a rebuild, use a writable Linux folder with Python 3.12, g++ and FFmpeg with libx264. On Debian, install `fonts-urw-base35`, `fonts-noto-cjk` and `libgl1`. The first render compiles the local C++ modules. Inspect the samples before rendering the entire film.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash release.sh samples 135 207 259 532 --width 960
WORKERS=3 bash release.sh master
```

Samples go to `output/Samples/` and the new film goes to `output/film.mp4`. Keep [output/Control/film.mp4](output/Control/film.mp4) for its aligned AAC stream. Move any previous `output/Cryogenic_sync.mp4` and `output/film.mp4` before rebuilding. The release loads the render module only during encoding so verification can run without a compiler.

## Cover prints

[16∶9 · 3840 × 2160](Covers/Cryogenic_16x9.png) · [4∶3 · 2880 × 2160](Covers/Cryogenic_4x3.png) · [Compact preview](Covers/Cryogenic_4x3.jpg) · [Layout script](scripts/sleeves.py)

## Credits and use

Music by Camellia feat. Petra Gurin, “Cryogenic”. The [repository licenses](../../LICENSE.md) cover original contributions. Music and third-party fonts retain their respective rights. See the original [Cut Glass Display lettering](art/fonts/CutGlass/字形说明.txt) and the bundled licenses for [Bodoni Moda](art/fonts/OFL.txt), [Poppins](art/fonts/Poppins/OFL.txt) and [Source Han Serif](art/fonts/SourceHan/LICENSE.txt).
