# 《rollback/Q》动态设计复刻练习

**简体中文** · [English](README.en.md)　｜　[首页](../../README.md) · [项目](../README.md) · [Skill](../../skills/README.md) · [下载](../../downloads/README.md)

**制作工具**　After Effects<br>
关联 Skill · [长卷拼贴](../../skills/longscroll-collage-motion/SKILL.md)

这是 [rollback/Q](https://www.bilibili.com/video/BV1Wb8p62ErY/) 的非官方长卷动态设计练习。可以直接打开收集好的 After Effects 工程，也可以阅读仓库里的重建脚本与拆解记录。

## 下载与文件

| 文件或目录 | 获取位置 | 内容与用途 | 使用注意 |
| --- | --- | --- | --- |
| [AE 收集包 ZIP](https://github.com/novahanser/ai-motion-creation/releases/download/rollback-q-v12/collected_v12.zip) | Release 附件 | AE 工程、素材、重建数据和收集报告 | 直接编辑时下载此包 |
| `rollback_replica_*.aep` | 工程包内 | 编辑 `RB_MAIN` 主合成 | 使用 After Effects 2024 |
| `(Footage)/` | 工程包内 | 收集后的 516 个素材文件 | 换设备时可在此处重连 |
| `_rebuild/project_collected.json`、`收集报告.txt` | 工程包内 | 核对重建 JSON、素材引用和收集结果 | 保留了收集时的本地路径 |
| [rollback-replica/](rollback-replica/README.md) | 仓库 | 重建脚本、工具和拆解记录 | 需另备图版和依赖，字体索引在本机生成 |

## 打开与检查

1. 完整解压收集包，保留目录结构。在 AE 中打开文件名以 `rollback_replica_` 开头的主工程。
2. 进入主合成 `RB_MAIN`，核对 1920 × 1080、24 fps、约 11.33 秒的画面。若提示缺失素材，请定位到 `(Footage)/`。
3. 原收集报告显示，收集时缺失素材为 0，工程使用 AE 自带效果，无第三方插件或字体依赖。换设备后仍需检查素材和效果。

工程包未包含原片、最终成片、重绘时的原始生成结果、生成脚本或旧版未使用素材。需要重建时，请先读[本机准备说明](rollback-replica/README.md#在本机准备)。使用 After Effects MCP 时需另行准备服务。

## 长卷拼贴 Skill

[longscroll-collage-motion](../../skills/longscroll-collage-motion/SKILL.md) 介绍长卷版面、视口路径和图层交接。可按 [Skill 索引](../../skills/README.md)安装，或直接阅读制作步骤。

> 用长卷拼贴的方式安排三个相邻画面，列出视口停靠点、切换方向、各图层的入场次序和需要核对的接缝。

## 署名与使用

项目仅供学习交流，禁止商业使用。Claude 完成了逐帧拆解、测量、After Effects 工程搭建和渲染。部分图像素材由 ImageGen 参考原片画面重绘，未直接截取原片画面。

转发前请检查工程、收集报告和重建 JSON 中的本地路径。原创部分的署名与非商业使用条件见[使用许可](../../LICENSE.md)。
