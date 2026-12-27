![Agent Skills: five portable workflows for coding agents](assets/cover.jpg)

[中文说明](README.zh-CN.md)  ·  [Download the collection](https://github.com/sh1ranY/agent-skills/archive/refs/heads/main.zip)

# Agent skills

Five portable workflows from my interface, video, research and writing projects. Each folder has an entry point, an example prompt and the supporting files it needs. Start with one skill.

| Skill | Try asking | Included |
| --- | --- | --- |
| [Frontend Design Spec](skills/frontend-design-spec/SKILL.md) | Which controls become difficult to use on a phone? | A responsive browser audit, a design worksheet and six short reference notes |
| [Video Diary](skills/video-diary/SKILL.md) | Where should I listen or watch again before exporting? | Contact sheets, a scene builder, local transcription and media checks |
| [Chat Draft Review](skills/chat-draft-review/SKILL.md) | Does this reply promise a time the sender never specified? | An optional macOS OCR helper for one selected image and draft comparison tests |
| [Research Cross-check](skills/research-crosscheck/SKILL.md) | Which observation would separate these two explanations? | A question card and an objection log |
| [Evidence Profile](skills/evidence-profile/SKILL.md) | Does this CV sentence confuse replay results with a bench test? | A claim review method and a worked example |

## Use one folder

Read the relevant `SKILL.md`, inspect any scripts and copy the **whole named folder** into your agent’s skills directory. In Codex, the personal location is `~/.codex/skills/`. Keep existing local versions separate. A project can also use the instructions directly from the repository. No scripts run on installation.

For a quick trial, give `$evidence-profile` this sentence and evidence in the same message.

> “The robot succeeded in 80% of physical tests.” The available records show ten software replays, eight successful tracks and one unscored hardware demonstration.

A useful answer assigns 8/10 to the replays and leaves physical success unmeasured.

The browser audit needs Node.js, `playwright-core` and Chrome. The video helpers use Python, FFmpeg and optional local tools described in the [setup notes](skills/video-diary/references/tools.md). The Swift utilities need macOS. The two research and writing workflows are text-only.

## Checks and limits

- All five skill descriptors passed structural validation. A synthetic page exposed a narrow-screen overflow, low contrast and a small control at the expected viewport.
- The [media self-test](skills/video-diary/scripts/selftest.py) detected six planted faults, rejected four invalid plans and rendered a two-second, 60-frame draft. One synthetic spoken sentence was transcribed locally. These fixtures cannot estimate performance on a film or a language corpus.
- Seven copy-comparison cases passed. Apple Vision read a synthetic three-line image. OCR can merge speakers or miss punctuation. No chat application, screen capture service or live messaging is included.
- The two text workflows include worked examples. Their effect on reviewer accuracy has not been evaluated.

## Related skills and influences

The [learner model](https://github.com/sh1ranY/learner-modeling-lab/tree/main/yincai-learner) and [STEM Study Vault](https://github.com/sh1ranY/stem-study-vault/tree/obsidian-skill/skills/stem-study-vault) stay with their tested examples and applications.

The research workflow adapts ideas from [Khazix’s multi-model article](https://www.woshipm.com/ai/6498266.html) and [Orca](https://github.com/stablyai/orca). The video workflow was informed by [Muzi’s editing checklist](https://github.com/TianyiDataScience/muzi-ai-jianji-bikeng-qingdan). These are references. No third-party tool bundle, personal archive or example conversation is shipped.
