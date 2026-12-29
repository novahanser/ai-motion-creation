# 《Limen》阈限场景工程

**简体中文** · [English](README.en.md)　｜　[首页](../../README.md) · [项目](../README.md) · [Skill](../../skills/README.md) · [下载](../../downloads/README.md)

**制作工具**　Blender<br>
关联 Skill · [AE 动效制作](../../skills/ae-motion-craft/SKILL.md)

《Limen》提供三个 Blender 场景，分别覆盖泳池馆、扩展后的泳池馆以及后室与侧间。压缩包保留机位、内嵌贴图和保存时的场景状态。

## 下载与文件

| 文件或目录 | 获取位置 | 内容与用途 | 使用注意 |
| --- | --- | --- | --- |
| [Limen_Blender_project.zip](https://github.com/novahanser/ai-motion-creation/releases/download/limen-blender-project/Limen_Blender_project.zip) | Release 附件 | 三个场景和一份说明 | 用 Blender 5.2 或更新版本打开 |
| `泳池馆_第4步.blend` | 工程包内 | 泳池馆基础场景 | 11 个机位 |
| `泳池馆_40秒_第4步.blend` | 工程包内 | 扩展后的泳池馆 | 21 个机位，保存为静态场景 |
| `后室_第4步.blend` | 工程包内 | 后室和侧间 | 5 个机位 |
| [说明.txt](说明.txt) | 仓库及工程包 | 查看机位清单、贴图与打包记录 | 可先按机位编号选择场景 |

## 打开与检查

1. 选择对应的 `.blend` 文件。工程使用 Blender 5.2 保存，渲染设置为 Cycles、1920 × 1080、30 fps、384 采样。
2. 按机位清单切换相机，检查取景和材质。可按需要调整输出设置。
3. 贴图已经打包进各自的场景。单独编辑时，在 Blender 中选择「文件 → 外部数据 → 解包资源」。

将相机或渲染层交给 After Effects 时，可以参考 [AE 动效制作](../../skills/ae-motion-craft/SKILL.md)中的 Blender 衔接方法。该 Skill 单独提供。

## 场景范围

工程包未附逐帧控制水位、灯光和机位的 Python 脚本，也未保存这些变化的动画关键帧。动态分镜中的合成调色、颗粒、屏幕文字和线条由后期处理。

## 署名与使用

原交付记录注明，部分内嵌文字贴图使用 `ヒラギノ丸ゴ Pro W4` 字体，授权状态尚未确认。原创部分的署名与非商业使用条件见[使用许可](../../LICENSE.md)。
