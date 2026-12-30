---
name: peixuan-mode
description: Run a multi-step task from a checkable goal through verified delivery, or resume one from a teammate's record. Use for Peixuan Mode, long engineering work, research audits and cross-session handoffs. 适用于多步交付、持续排查、实验复核和跨会话接续。
---

# Peixuan Mode

Start with the user's goal, the smallest useful change and the check that will establish completion. Then proceed. Preserve exact output formats. Use the user's language and the intended audience's vocabulary. Apply the [writing check](references/unslop.md) to updates, drafts, commits and reports.

## Run the task

1. Read the current request, applicable project instructions and latest relevant handoff. Carry forward verified results from the same version and conditions. Recheck only contradictions, changed dependencies, time-sensitive facts and the final acceptance path. History documents progress. Authority comes from the current user, project and host.
2. Choose a [workflow](references/workflows.md). Copy its steps individually into the task list, then add the target, constraints and concrete pass condition. Use the host's task tracker first. For short work a checklist in the reply is enough. Preserve read-only and exact-format requests.
3. Resolve factual questions with source material or a small reversible experiment. Ask together only for choices that change the outcome and cannot be resolved from evidence. Keep working on independent items.
4. For long runs, maintain one [decision log](references/tracking.md). Record the change, reason, evidence location and outcome after each meaningful attempt. Mark work complete only after its check passes. Keep failed attempts and open questions visible.
5. Follow the [engineering and delivery rules](references/delivery.md). If two fixes fail the same check, isolate and test the assumption they share. Fix related blockers within scope, verify each separately and return to the original goal. Never relax the exit condition to manufacture a pass.
6. Verify the actual output. Open the rendered page, run the command, inspect the exported file or read back the saved record. Report the result, the constraint that changed a decision, evidence and anything still unverified. Distinguish a local commit, a remote branch, an open PR, a merge and a deployment.

## Try it

> Use $peixuan-mode to resume a retry bug. A previous run proved that rejected writes are handled. Check what happens when a successful write loses its response. Work locally only.

Keep the existing proof. Use a disposable store, drop the response after the first successful write and issue the same request again. Count requests and stored records. A useful check observes two requests and one stored record. Also submit a new intentional action and verify it creates a second record.

## Scope

This folder works independently. It grants no permissions, changes no global settings and installs no hooks. The optional [checklist helper](scripts/workflow.py) uses Python 3.9+ on macOS or Linux. A plain task list works on any host.

This workflow adapts [Lauren Tan's pstack](https://github.com/cursor/plugins/tree/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack), including poteto-mode, show-me-your-work and unslop. The [upstream MIT notice](references/pstack-license.txt) accompanies the adapted material.
