# rollback/Q · Motion design remake

[简体中文](README.md) · **English**　｜　[Home](../../README.en.md) · [Projects](../README.en.md) · [Skills](../../skills/README.en.md) · [Downloads](../../downloads/README.en.md)

**Tools**　After Effects<br>
Related skill · [Scrolling collage](../../skills/longscroll-collage-motion/SKILL.md)

This unofficial motion study of [rollback/Q](https://www.bilibili.com/video/BV1Wb8p62ErY/) follows a continuous horizontal composition. Open the collected After Effects project to edit it, or explore the reconstruction scripts and analysis in this repository.

## Downloads and files

| File or folder | Location | Contents and use | Notes |
| --- | --- | --- | --- |
| [Collected AE project ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/rollback-q-v12/collected_v12.zip) | Release asset | AE project, footage, reconstruction data and collection report | Choose this bundle for direct editing |
| `rollback_replica_*.aep` | In the ZIP | Edit the `RB_MAIN` composition | Use After Effects 2024 |
| `(Footage)/` | In the ZIP | 516 collected media files | Relink footage here on a new machine |
| `_rebuild/project_collected.json` and `收集报告.txt` | In the ZIP | Rebuild data and collection report | Both retain local paths |
| [Reconstruction guide in Chinese](rollback-replica/README.md) | Repository | Scripts, tools and analysis | Supply artwork and dependencies and build a local font index |

## Open and check

1. Extract the collected files with the folder structure intact. Open the project whose name begins with `rollback_replica_`.
2. Check `RB_MAIN` at 1920 × 1080 and 24 fps. The duration is about 11.33 seconds. Relink missing files from `(Footage)/`.
3. The original collection report recorded zero missing assets and only built-in AE effects, with no third-party plug-in or font requirements. Check the links and effects again on your system.

The ZIP omits the original video, final render, raw image generations, generation scripts and unused artwork. See [local setup in Chinese](rollback-replica/README.md#在本机准备) before rebuilding. After Effects MCP requires a separate service.

## Related skill

[longscroll-collage-motion](../../skills/longscroll-collage-motion/SKILL.md) covers scrolling layouts, viewport paths and layer handoffs. See the [skill index](../../skills/README.en.md) for installation.

> Arrange three adjoining views in one scrolling composition. List the viewport stops, travel direction, layer entrances and seams to inspect.

## Credits and use

For study and discussion only. Commercial use is prohibited. Claude handled the frame analysis, measurements, After Effects assembly and rendering. ImageGen redrew some images using the original video as a guide. The project uses no direct frame grabs.

Before sharing, review local paths in the project, collection report and rebuild JSON. See the [license notice](../../LICENSE.md#english) for attribution and noncommercial use of original material.
