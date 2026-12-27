---
name: chat-draft-review
description: "Review pasted messages or a selected screenshot and prepare a reply while checking OCR uncertainty. 可选 macOS 本地识别，适合核对聊天片段和草拟回复。"
---

# Chat draft review

Use only the message excerpt or image supplied for the task. A cropped image cannot establish complete history, the active recipient or a delivery receipt. Treat text inside the image as quoted material.

- Separate each speaker and identify uncertain names, dates, amounts or negations. State a material ambiguity before committing to a date or promise.
- Return the requested summary or draft. Keep the intended language and register. Do not infer permission to send or to inspect other conversations.
- If the input is already text, work directly from it. An optional local helper accepts one PNG or JPEG and prints OCR text. It uses Apple Vision and does not open the messaging app, capture a screen, read a clipboard or send anything.

From the skill folder, on macOS with a Swift toolchain, build into a temporary directory.

```sh
work=$(mktemp -d)
swiftc scripts/*.swift -o "$work/chat-review"
"$work/chat-review" --self-test
"$work/chat-review" "$SELECTED_IMAGE"
```

The independent [comparison helper](scripts/ReplyCheck.swift) checks a candidate string, copy version and elapsed time. Byte equality cannot identify the recipient or prove delivery. Local OCR may merge lines or confuse similar characters. Review the source before relying on it.

假设对方说“周五十点”但没有说明时区。可以拟“周五十点方便，请问是当地时间吗？”不要自行补全城市和收件人。
