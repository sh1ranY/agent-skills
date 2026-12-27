---
name: frontend-design-spec
description: "Review a rendered interface against its design system, then find responsive layout, typography, contrast and control-size issues. 用于前端规范检查、响应式验收与界面修复。"
---

# Frontend design review

Identify the main task and the viewports that matter. Check the applicable DESIGN.md, theme tokens and components before recommending visual changes. Preserve established interactions. If a project has no documented choices, use the [optional worksheet](assets/DESIGN.template.md) to record only the decisions needed for this review.

## Select a reference

Start with the project’s own conventions. These short Chinese notes link to primary guidance. Use the one that fits the interface.

- Native and mobile layouts — [Apple](references/apple.md), [Material](references/material.md)
- Business software and data-dense panels — [Ant](references/ant.md), [Carbon](references/carbon.md)
- Collaboration and productivity — [Fluent](references/fluent.md), [Atlassian](references/atlassian.md)

## Inspect the rendered result

Capture representative desktop and mobile states with synthetic data. Include a difficult state such as a long heading, an error, a narrow table or an open menu. Compare headings, useful whitespace, reading order, keyboard focus and the first available action.

For measurements, run [audit.mjs](scripts/audit.mjs) from a project with `playwright-core` and Chrome installed. Use the actual path to the script and an authorised preview URL. The optional `CHROME_PATH` points to a browser executable. Every run makes a new local `.ui-audit-*` directory with PNG screenshots and a JSON report. Keep it out of public commits. A page may make its own network requests.

```sh
node "$SKILL_DIR/scripts/audit.mjs" "$PREVIEW_URL" 390,1280
```

Treat reported contrast, small controls, clipped text and overflow as leads. Check images, translucent overlays, gradients and intentionally scrollable regions by eye. The script samples default page states. It does not operate menus, establish compliance or replace accessibility testing.

Report the viewport, visible symptom, impact and evidence for each finding. When edits are requested, fix the shared cause and repeat the affected interaction at the same widths.

示例请求为「检查窄屏下的表格、导航与第一步操作。区分允许横滑的数据区和整页意外溢出，说明证据与尚未检查的状态。」
