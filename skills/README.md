# Skill 索引

这里整理仓库中的 AI 助手 Skill。每份 Skill 记录适用场景、思路和操作方法。

原创 Skill 说明采用 CC BY-NC 4.0，随附原创脚本采用 PolyForm Noncommercial 1.0.0。使用范围与署名见[许可说明](../LICENSE.md)。

| Skill | 说明 | 相关项目 |
| --- | --- | --- |
| [motion-design-judgment](motion-design-judgment/SKILL.md) | 动态设计、字体、构图与动效的分析和判断方法 | [《Exoplanetary Mirage》小样](../projects/exoplanetary-mirage/README.md) |
| [longscroll-collage-motion](longscroll-collage-motion/SKILL.md) | 长卷拼贴动效的分析、设计、AE 搭建与复刻方法 | [《rollback/Q》复刻练习](../projects/rollback-q/README.md) |
| [ae-motion-craft](ae-motion-craft/SKILL.md) | 工程搭建、关键帧、Blender 合成和逐帧验证，附通用脚本 | — |
| [design-chrome-cobalt-light-core](design-chrome-cobalt-light-core/SKILL.md) | Y2K/Metal Heart 风格设计 | — |

根目录的旧 Skill 副本保留用于兼容已有链接；后续维护以分类目录中的版本为准。旧 Skill 的参考实现见 [rollback-replica](../projects/rollback-q/rollback-replica/README.md)，使用时还需对应的素材、工具和环境；详见项目说明。

后续添加 Skill 时，可使用 `skills/<skill-name>/SKILL.md` 的结构，并把该 Skill 需要的参考文档或脚本放在同一目录下。使用时可将 Skill 文件及其引用的配套资料一同提供给支持 Skill 的 AI 助手，或按所用工具的说明导入。

可下载打包版本：[motion-design-judgment.skill](motion-design-judgment.skill) · [longscroll-collage-motion.skill](longscroll-collage-motion.skill) · [ae-motion-craft.skill](ae-motion-craft.skill) · [chrome-light-core.zip](chrome-light-core.zip?raw=true)。打包版本不含测试用例；需要测试时请使用完整的 Skill 目录。
