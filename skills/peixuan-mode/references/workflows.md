# Workflow checklists

Pick one primary workflow. Prepend `resume` for a handoff. Add `continuous` for a sustained run or `pr` for authorized remote delivery. Order steps by dependency. Reuse the evidence when two steps require the same check. A limit in the current request takes priority over the template.

## quick · Short question or small edit

- [ ] Confirm the requested result and the current constraints.
- [ ] Answer or edit the requested item and verify the result and format.

## resume · Continue prior work

- [ ] Carry forward verified results, artifact locations and open items.
- [ ] Check relevant changes or conflicts and continue with the first unfinished item.

## investigate · Investigation or read-only review

- [ ] State the decision, available evidence and a finding that would change it.
- [ ] Check original sources, actual behavior or records for the same version.
- [ ] Test the strongest alternative explanation and label remaining uncertainty.
- [ ] Report findings by impact with evidence and respect the read-only scope.

## feature · New behavior

- [ ] Define the user action, intended outcome and behavior to preserve.
- [ ] Trace callers, data ownership, concurrent writes and available project checks.
- [ ] Implement one complete path and handle its boundaries, errors and retries.
- [ ] Exercise the final entry point and adjacent behavior, then review the diff.

## fix · Bug or broken tool

- [ ] Pin the version, input and failure condition and reproduce the symptom.
- [ ] Trace the first incorrect state and choose a test that could disprove the cause.
- [ ] Fix the cause and add a regression check. Test shared assumptions after two failures.
- [ ] Repeat the original action and check the failure path and adjacent behavior.

## refactor · Redesign or migration

- [ ] Confirm ownership, callers, data, existing guarantees and the recovery path.
- [ ] Derive the target design and decide what to keep, migrate and retire.
- [ ] Migrate and verify in stages before retiring unused internals.
- [ ] Check old and new scenarios, saved data, compatibility and recovery.

## prototype · Compare designs

- [ ] Define the uncertainty and the criteria that would settle it.
- [ ] Run the smallest comparable trials using the same inputs.
- [ ] Choose a path from the evidence and state its tradeoffs and remaining risks.

## benchmark · Measurement or research

- [ ] Define the primary metric, workload, failures, guardrails and stop condition.
- [ ] Inspect measurement code, calibrate with controls and record versions.
- [ ] Match inputs, alternate or blind runs, and retain failures and missing results.
- [ ] Check the explanation and report sample size, variation and inference limits.

## writing · Document or media

- [ ] Identify the audience, language, source material, requested stage and format.
- [ ] Verify attribution, evidence and disclosure scope before drafting.
- [ ] Edit for clarity, recheck claims, numbers and citations, and inspect the deliverable.

## course · Explanation or interactive practice

- [ ] Locate the relevant material and establish the learner's current question.
- [ ] Explain the idea, terminology and a worked example that can be checked.
- [ ] Give the requested solution or ask one question and wait for the learner's reasoning.

## bank · Shared content maintenance

- [ ] Identify the authoritative record, current revision, stable IDs and protected fields.
- [ ] Use the project's preview and update path within the authorized scope.
- [ ] Read back the change and verify dependent views, links and existing progress.

## skill · Author or revise a skill

- [ ] Specify an observable error, a matching request and a nearby request to skip.
- [ ] Check host behavior, shared sources and backups. Write a short entry point.
- [ ] Validate discovery, scripts, negative cases and rollback. Label untested behavior.

## continuous · Sustained work

- [ ] Write the exit condition and authority limits and start a single decision log.
- [ ] Record each assumption, change, test and result as the run progresses.
- [ ] Resolve related blockers separately and return to the main acceptance check.
- [ ] Evaluate the original condition and report anything still blocked.

## pr · Authorized pull request

- [ ] Check ownership, visibility, base, work branch, existing PRs and staged content.
- [ ] Review the diff, remove sensitive material and verify each commit.
- [ ] Push the work branch and open a ready PR or update the matching one.
- [ ] Read back the head, base, URL, draft status and checks.

## review · Review feedback and CI

- [ ] Match each review comment or failing check to the relevant revision.
- [ ] Reproduce valid issues, fix them and support disagreements with evidence.
- [ ] Update the authorized branch, verify check status and follow up as agreed.
