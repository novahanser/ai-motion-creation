# GAME CHANGER · Layered project

[简体中文](README.md) · **English**　｜　[Home](../../README.en.md) · [Projects](../README.en.md) · [Skills](../../skills/README.en.md) · [Downloads](../../downloads/README.en.md)

**Tools**　After Effects<br>
Related skill · [Motion in After Effects](../../skills/ae-motion-craft/SKILL.md)

This 16-bit After Effects project separates interface graphics, type and selected motion into editable layers. More complex elements use PNG sequences. The main composition, `GAME_CHANGER_成片`, runs for 642 frames at 1920 × 1080 and 30 fps, or 21.4 seconds.

## Downloads and files

| File or folder | Location | Contents and use | Notes |
| --- | --- | --- | --- |
| [Layered AE project ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/game-changer-ae-layered/GAME_CHANGER_AE_layered.zip) | Release asset | Collected AE project, footage and report | Extract the full ZIP. A separate film is not included. |
| `GAME_CHANGER_AE_图层版.aep` | In the ZIP | Main composition and layers | Keep the relative path to `(素材)/` |
| `(素材)/` | In the ZIP | PNG sequences, stills and WAV audio | Relink missing files from here |
| `GAME_CHANGER_AE_图层版 报告.txt` | In the ZIP | 58 footage items covering 6,493 media files | 6,495 files including the project and report |
| [Production notes in Chinese](制作记录.md) | Repository | Layer construction and AE troubleshooting | The local scripts mentioned in the notes are outside the ZIP |

## Open and check

1. Check footage, fonts and expressions. The project uses built-in effects. Fonts are excluded. According to the notes, only two hidden text layers use Dogica Pixel, so its absence does not affect the image.
2. Open `GAME_CHANGER_成片`. The 480 × 270 pixel art scales up to 400%. Sparks, intake frames, the sinking map, the final artwork and interface, and the title glow source use Draft quality.
3. Keep **Quality** set to **Current Settings** when rendering. Forcing Best can soften pixel edges through interpolation.

## Editable elements and motion

### Final artwork

The composition `最后一格·画（点阵 480×270）` has six layers for the fire base, mecha and sky, flames, figure, hair and cape.

- **Mecha and sky** move vertically with position keys. The interface follows a control layer.
- **Hair and cape** use Wave Warp and Posterize Time. The hair stays pinned at the top, the cape at the shoulder. Adjust amplitude and speed in Effect Controls.
- **Flames** rise using a six-image displacement loop and time remapping. Change maximum displacement to adjust their movement.
- **Brightness** uses the `控制：暗几档` slider with keyframes starting at frame 595.

### Final interface

The composition `最后一格·界面（点阵 480×270）` separates the lock, rings, lower rail, corners, meters, readouts and title into layers and precompositions. Change a rectangle’s width to edit a health bar, or shift keyframes to retime an entrance.

Hidden text layers, number strips and expressions drive the readouts. Fill, masks and Gradient Wipe animate the title and some raster text. Some small lettering uses a separate 1920 × 1080 composition.

### Other motion

- **Sparks** cycle through six images using time remapping on sixteenth notes at 149 BPM. They follow the brightness control.
- **Intake frames** use eight shapes and the main rail. Adjust layer in and out points to change their timing.
- **Glitches** combine displaced bars, shuffled blocks and color fringes. Edit the hold keyframes to change each step.
- **Sword icon** in `06 状态` covers the original during frames 115–156. The 27 × 32 design aligns its blade, gem, guards, grip and pommel on a 45° axis. The packaged file is `(素材)/图层版：状态页的剑图标（照原样斜着，只修歪）/图标_01_剑_斜_屏里_108x128.png`. The pixel source and generator are separate.

## PNG sequences

Each of the ten rendered sequences contains 642 frames. The elements within a sequence remain raster images.

| Sequence | Contents |
| --- | --- |
| G | Glow source |
| T01 and T10 | Wings, rails and interface outside the screen |
| T02 | Artwork inside the screen |
| T04 | Block transitions |
| T05 | Counters, rings, routes and locks |
| T06 and T08 | Track diagram, main artwork and inset windows |
| T07 | Warning bands and assembly interface |
| T11 | Opening band, title and nameplate |

## Audio and project checks

The 21.4-second WAV has a short treatment over the last 10 ms to prevent a click. The collection notes report that all 58 footage items were relinked and twelve frames were compared pixel by pixel. Check footage, expressions, fonts and render settings again after moving the project.

## Credits and use

Music and other third-party content retain their own terms. See the [license notice](../../LICENSE.md#english) for attribution and noncommercial use of original material.
