# magical, very magical world · Animation excerpt

[简体中文](README.md) · **English**　｜　[Home](../../README.en.md) · [Projects](../README.en.md) · [Skills](../../skills/README.en.md) · [Downloads](../../downloads/README.en.md)

**Tools**　Python / OpenGL<br>
Related skills · [Collage layout](../../skills/design-constructed-collage/SKILL.md) · [Graphic motion](../../skills/compose-graphic-motion/SKILL.md) · [Storyboarding to music](../../skills/direct-rhythm-pv/SKILL.md)

[![Star post · a swallow, an iris and twelve delivery marks](covers/IRIS-VII-R13-16x9.jpg)](covers/IRIS-VII-R13-16x9.jpg)

A paper crane leaves an open palm. The hand stays raised as the camera moves on. In the last transfer the fold, the iris and a small label reach peak entrance speed on three consecutive frames. A gold ring takes the red centre out of view.

This unofficial animation test covers 02:42–03:21 of Camellia’s *magical, very magical world*. Python lays out the shots and lettering. OpenGL shaders combine the illustrated plates, masks and print effects. The video includes fast motion and brief changes in brightness.

[Release notes](https://github.com/novahanser/ai-motion-creation/releases/tag/iris-vii-r13) · [Edit a shot](docs/editing.md) · [Cover layouts](docs/covers.md) · [Reproduction checks](docs/verification.md)

## Downloads and files

| File or folder | Location | Contents and use | Notes |
| --- | --- | --- | --- |
| [Complete project ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/iris-vii-r13/IRIS-VII-R13-Source.zip) | Release asset | Editable project · Source, plates, masks, timing data, three skills and an offline comparison | Extract the entire folder |
| [Silent film (MP4)](https://github.com/novahanser/ai-motion-creation/releases/download/iris-vii-r13/IRIS-VII-R13-silent.mp4) | Release asset | Silent film · 38.7 seconds, 1920 × 1080 at 30 fps | No audio track |
| [Cover art ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/iris-vii-r13/IRIS-VII-R13-Covers.zip) | Release asset | Cover set · 16∶9 and 4∶3 layouts | Full-size PNG and JPEG preview for each |
| [Three-skill bundle (ZIP)](https://github.com/novahanser/ai-motion-creation/releases/download/iris-vii-r13/IRIS-VII-R13-Skills.zip) | Release asset | Three production skills · Layout, graphic animation and music direction | Install separately or use the copies in the project ZIP |
| [SHA256SUMS.txt](https://github.com/novahanser/ai-motion-creation/releases/download/iris-vii-r13/SHA256SUMS.txt) | Release asset | Checksums · SHA-256 for the four assets above | Check before extracting |

For offline editing, extract the **Complete project ZIP**. It includes the artwork and data needed for rendering. GitHub’s automatic “Source code” downloads contain a repository snapshot. Supply a local recording if you want sound.

| Timeline | Animation test |
| --- | --- |
| Edit | 30 fps · F0–1169 · song interval [02:42.000, 03:21.000) |
| Final cut | 38.700 s · 1920 × 1080 · 1,161 frames · H.264 at a target of 9 Mbps |
| Head trim | F9 becomes playback P0 at song time 02:42.300. P1055 is F1064 |
| Sound | Video only by default. Local music can be trimmed, attenuated and faded on export |

## Open and check

After extraction, open [the local comparison](docs/entry.html#en) in a browser. The upper image shows the final cut and the lower one shows a faster entrance. At F1064 the two red centres are 68 px apart. Step from F1092 to F1093 to see the gold ring take over. The [2.4-second silent clip](docs/entry-silent.mp4) also plays independently.

| Task | Starting point |
| --- | --- |
| Direct camera moves and local motion against sound | [direct-rhythm-pv](../../skills/direct-rhythm-pv/SKILL.md) · [Compare two entrances](../../skills/direct-rhythm-pv/guides/compare-entry.md) |
| Stage graphics, occlusion and overlapping action | [compose-graphic-motion](../../skills/compose-graphic-motion/SKILL.md) · [Hold and release](../../skills/compose-graphic-motion/guides/entry-and-release.md) |
| Build a graphic identity and reflow the last shot | [design-constructed-collage](../../skills/design-constructed-collage/SKILL.md) · [Cover layouts](../../skills/design-constructed-collage/guides/cover-reflow.md) |

Each skill works separately. Copy its complete folder, including the guides, scripts and any interface metadata, to the skill directory used by your tool. The instructions are in Chinese.

## Reproduce

Run these PowerShell commands from the folder containing this page. The file checks and entry-speed test use only the Python 3.11+ standard library.

```powershell
python tools/check_release.py --strict
$build = (Get-Item -Path "./project/make*.py").FullName
python $build verify
python -I ../../skills/direct-rhythm-pv/scripts/compare_entry.py --selftest
```

The renderer was tested on Windows x64, CPython 3.13 and OpenGL 4.1. These PowerShell commands keep the environment and the render outside the checkout. Allow about 6 GB for a complete master and review. Start with stills before rendering the full sequence.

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

These commands write to `../iris-output/`. The silent film starts with `IRIS` and the draft is `preview.mp4`. Set `$dest` to change the output directory. To add music to a downloaded MP4, replace the first line below with `$film = "../film.mp4"` using your local file path.

```powershell
$film = (Get-Item -Path "$dest/IRIS*[0-9].mp4").FullName
& $py $build dub --video $film --music "../song.flac" --dest $dest
```

The default source region starts at 162 seconds and lasts 39 seconds. For a prepared 39 s cut use `--offset 0`. The new filename ends in `_local.mp4`. The command copies the compressed video packets. See [editing notes](docs/editing.md), [verification](docs/verification.md) and [material notes](NOTICE.md).

## Cover prints

[16∶9](covers/IRIS-VII-R13-16x9.jpg) · [4∶3](covers/IRIS-VII-R13-4x3.jpg) · [Layouts and printing](docs/covers.md)

```powershell
$covers = (Get-Item -Path "./project/covers*.py").FullName
& $py $covers --height 2160 --scale 2 --out "../iris-output/covers"
```

The two PNG prints measure 3840 × 2160 and 2880 × 2160. The scale, arc, postmark and title baseline are positioned separately in each layout.

## Credits and use

[Materials and music credit](NOTICE.md) · [License](../../LICENSE.md). The repository’s noncommercial terms cover authorized original work. Music, typefaces and other third-party rights remain separate.
