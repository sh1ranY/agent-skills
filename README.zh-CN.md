![智能体技能集：五套可移植的工作流](assets/cover.jpg)

[English](README.md)  ·  [下载合集](https://github.com/sh1ranY/agent-skills/archive/refs/heads/main.zip)

# 一套协作模式与五个专项技能

每个目录都是一份独立工作流。选一个实际问题，先打开对应的 `SKILL.md`。我的日常环境中还有私人档案和应用连接，公开版只保留可复用的做法、脚本与虚构例子。

## Peixuan Mode

[Peixuan Mode](skills/peixuan-mode/SKILL.md) 让智能体从上次已验证的结果继续，逐项跟进任务，记录决定并检查最终交付。[15 套清单](skills/peixuan-mode/references/workflows.md) 覆盖调试、科研、教学、PR 等场景。只安装这一个目录就能使用。

> 用 `$peixuan-mode` 接着排查保存失败。上次已查过写入前被拒绝的情况，这次模拟写入成功但回包丢失，验证重试后到底存了几条。只在本地做。

[可选的 Python 工具](skills/peixuan-mode/references/tracking.md) 支持 macOS 和 Linux。安装不会修改全局设置，提交和发布沿用你自己的授权。流程与写作检查参考 [Lauren Tan 的 pstack](https://github.com/cursor/plugins/tree/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack)，附有 [原作许可](skills/peixuan-mode/references/pstack-license.txt)。

## 五个专项技能

| 入口 | 适合的任务 | 试一句 |
| --- | --- | --- |
| [前端设计验收](skills/frontend-design-spec/SKILL.md) | 多宽度截图，检查溢出、对比度和交互面积 | 检查桌面和手机上第一个操作能不能看见。 |
| [视频日记](skills/video-diary/SKILL.md) | 选材、带时码采样、字幕与导出检查 | 标出需要回看的三处片段，先不剪。 |
| [聊天草稿核对](skills/chat-draft-review/SKILL.md) | 核对指定截图或文字，起草回复 | 分清谁承诺了什么，标出时间歧义。 |
| [科研交叉复核](skills/research-crosscheck/SKILL.md) | 保留独立意见、追踪分歧、决定补什么实验 | 给两种解释各找一个反例，提出最小区分实验。 |
| [个人项目证据核对](skills/evidence-profile/SKILL.md) | 复盘项目，核对简历是否把仿真写成实测 | 把下列材料写成两句准确的项目经历。 |

## 使用

读过脚本后，把需要的完整目录放进所用工具的技能目录。Codex 的个人目录可用 `~/.codex/skills/`。已有同名版本时先比较，避免覆盖自定义设置。也可以直接打开说明使用。

例如，给 `$evidence-profile` 一份虚构记录，十段软件回放成功八段，另有一次未计分的硬件演示。合适的表述会把 8/10 明确归给回放，硬件成功率留空。

## 验证与限制

六个入口均通过格式校验。[Peixuan Mode 自检](skills/peixuan-mode/scripts/selftest.py) 覆盖任务清单、私有记录、续做和并发更新。

前端脚本在合成页面识别了窄屏溢出、低对比度和过小按钮。视频脚本检出六种预置问题，拒绝四份无效剪辑计划，实际渲染了 2 秒 60 帧样片，并通过一条合成语音的本地转写。聊天组件通过七项文本核对测试，识别了一张三行合成图片。

这些检查只覆盖列出的场景。OCR 可能混淆说话人，转写仍需回听。两个纯文字工作流未评估对研究结论的影响。视频环境见[工具说明](skills/video-diary/references/tools.md)。聊天识别工具仅处理选定图片，未附真实聊天、自动截屏或消息发送功能。

[学习证据与路径](https://github.com/sh1ranY/learner-modeling-lab/tree/main/yincai-learner)和 [STEM Study Vault](https://github.com/sh1ranY/stem-study-vault/tree/obsidian-skill/skills/stem-study-vault)随各自项目维护。科研与剪辑工作流的参考来源列在[英文页](README.md)。
