# Limen · Liminal scenes

[简体中文](README.md) · **English**　｜　[Home](../../README.en.md) · [Projects](../README.en.md) · [Skills](../../skills/README.en.md) · [Downloads](../../downloads/README.en.md)

**Tools**　Blender<br>
Related skill · [Motion in After Effects](../../skills/ae-motion-craft/SKILL.md)

The three Blender scenes cover a swimming pool, an extended view of the pool and a set of backrooms with a side room. Each file keeps its camera setups and packed textures.

## Downloads and files

| File or folder | Location | Contents and use | Notes |
| --- | --- | --- | --- |
| [Blender scenes ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/limen-blender-project/Limen_Blender_project.zip) | Release asset | Three Blender scenes and a guide | Use Blender 5.2 or later |
| `泳池馆_第4步.blend` | In the ZIP | Pool hall | 11 cameras |
| `泳池馆_40秒_第4步.blend` | In the ZIP | Extended pool hall | 21 cameras in a static scene |
| `后室_第4步.blend` | In the ZIP | Backrooms and side room | Five cameras |
| [Scene notes in Chinese](说明.txt) | Repository | Camera list, textures and packaging notes | Also included in the ZIP |

## Open and check

1. Open a scene and check the Cycles settings. The files were saved in Blender 5.2 at 1920 × 1080, 30 fps and 384 samples.
2. Use the camera list to check framing and materials, then adjust output settings as needed.
3. To edit packed textures separately, use **File → External Data → Unpack Resources**.

For a handoff to After Effects, the standalone [motion skill](../../skills/ae-motion-craft/SKILL.md) covers Blender cameras and render layers.

## Scene coverage

The bundle contains static scenes. It omits the frame-by-frame Python controls for water level, lighting and camera movement. These changes were never saved as animation keys. The animatic used post-production for grading, grain, text and linework.

## Credits and use

The production notes flag an unresolved license question for `ヒラギノ丸ゴ Pro W4` in some packed text textures. See the [license notice](../../LICENSE.md#english) for attribution and noncommercial use of original material.
