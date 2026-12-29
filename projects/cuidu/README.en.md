# Cuidu · Prompts and workflows

[简体中文](README.md) · **English**　｜　[Home](../../README.en.md) · [Projects](../README.en.md) · [Skills](../../skills/README.en.md) · [Downloads](../../downloads/README.en.md)

**Tools**　ComfyUI / MiniMax H3 / Seedance<br>
Related skill · [Storyboarding to music](../../skills/direct-rhythm-pv/SKILL.md)

Two prompt documents and four groups of MiniMax H3 workflows cover shot planning, structure videos and loops using a first and last frame. The bundle includes seven ComfyUI JSON templates.

## Downloads and files

| File or folder | Location | Contents and use | Notes |
| --- | --- | --- | --- |
| [Prompts and workflows ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/cuidu-project-20261115/CuiDu_Prompts_Workflows.zip) | Release asset | Two prompt documents, seven templates and instructions | Supply your own models and media |
| `翠杜_H3提示词.md` | In the ZIP | H3 prompts by shot | Replace local paths and input material |
| `翠杜_分镜Seedance提示词.md` | In the ZIP | Seedance storyboard prompts | Update file references for your machine |
| `H3工作流模板/` | In the ZIP | Three groups of structure video workflows and one loop workflow | Choose by input type |
| `H3工作流模板/使用说明.md` | In the ZIP | Required nodes, models and inputs | The 0.8 MP single-image template with 36 steps is API-only |

## Open and check

1. Read the instructions included with the workflows and confirm the ComfyUI version, custom nodes and models required by your template.
2. When changing the structure video and image, start with the 0.4 MP single-image template. The dual-image template uses timing offsets tailored to its original inputs. For loops, choose the first-and-last-frame template.
3. Load the interface JSON in ComfyUI. Select your files and models and check nodes and connections. Use the API JSON to submit workflows from a script.

The separate [storyboarding skill](../../skills/direct-rhythm-pv/SKILL.md) can help plan cuts to music.

## Credits and use

The prompt documents retain local paths. Update them on your machine and review them before sharing. Your models and media retain their respective terms. See the [license notice](../../LICENSE.md#english) for attribution and noncommercial use of original material.
