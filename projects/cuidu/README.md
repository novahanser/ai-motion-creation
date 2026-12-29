# 《翠杜》提示词与工作流

**简体中文** · [English](README.en.md)　｜　[首页](../../README.md) · [项目](../README.md) · [Skill](../../skills/README.md) · [下载](../../downloads/README.md)

**制作工具**　ComfyUI / MiniMax H3 / Seedance<br>
关联 Skill · [音乐分镜](../../skills/direct-rhythm-pv/SKILL.md)

这里收录《翠杜》的两份分镜提示词文档和四组 MiniMax H3 工作流。七份 ComfyUI JSON 模板涵盖结构视频参考和首尾帧循环。

## 下载与文件

| 文件或目录 | 获取位置 | 内容与用途 | 使用注意 |
| --- | --- | --- | --- |
| [CuiDu_Prompts_Workflows.zip](https://github.com/novahanser/ai-motion-creation/releases/download/cuidu-project-20261115/CuiDu_Prompts_Workflows.zip) | Release 附件 | 两份提示词、七份工作流模板和使用说明 | 不含模型、图片、视频或音频 |
| `翠杜_H3提示词.md` | 工程包内 | 查看 H3 各镜头的提示词 | 按镜头替换参考素材和路径 |
| `翠杜_分镜Seedance提示词.md` | 工程包内 | 查看 Seedance 分镜提示词 | 按本机目录调整文件引用 |
| `H3工作流模板/` | 工程包内 | 三组结构视频参考模板和一组首尾帧循环模板 | 按输入类型选择 JSON 文件 |
| `H3工作流模板/使用说明.md` | 工程包内 | 核对节点、模型和输入要求 | 0.8 MP、36 步的单图参考模板仅提供 API 版 |

## 打开与检查

1. 解压后先读包内的工作流使用说明，核对所选模板需要的 ComfyUI 版本、节点和模型。
2. 更换结构视频和参考图时，建议从 0.4 MP 的单图参考模板开始。双图参考模板的时序补偿针对原素材。制作循环片段时选择首尾帧模板。
3. 在 ComfyUI 中打开界面版 JSON，重新指定素材与模型，检查缺失节点及输入连接。通过脚本提交工作流时使用 API 版。

需要按音乐安排镜头次序和切点时，可以使用独立的[音乐分镜 Skill](../../skills/direct-rhythm-pv/SKILL.md)。

## 署名与使用

提示词文档保留了制作时的本地路径。换设备使用时请调整路径，转发前请检查文档内的目录信息。

原创部分的署名与非商业使用条件见[使用许可](../../LICENSE.md)。自备素材和模型按各自条款使用。
