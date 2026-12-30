# Checklist and decision log

Use an existing tracker when the project has one. If the user requests a read-only review, keep progress in the conversation. For local, multi-step work the optional helper stores a checklist and one tab-separated decision log under `~/.codex/peixuan-runs/<run>/`. It never commits, publishes or starts services.

The commands below work from the skill directory on macOS or Linux with Python 3.9 or later. The first two commands only print the available workflows or selected tasks.

```sh
python3 scripts/workflow.py list
python3 scripts/workflow.py plan fix
```

## Example with local files

Choose a new identifier. An existing identifier is never overwritten. Set `--root` before the command to choose a different private directory. This example uses a disposable folder and a fictional issue.

```sh
root="$(mktemp -d)"
python3 scripts/workflow.py --root "$root" start retry-01 fix --goal "Keep one row after a retry"
python3 scripts/workflow.py --root "$root" status retry-01
python3 scripts/workflow.py --root "$root" tick retry-01 1
python3 scripts/workflow.py --root "$root" log retry-01 reproduce "Drop the first response" "The write may have succeeded" "case-01" "Two requests produced two rows"
python3 scripts/workflow.py --root "$root" add retry-01 "Check a deliberate second action"
```

After verifying each remaining step, use `tick` with its number. Use `status` to resume. The `check` command returns a nonzero status while any item is open or a continuous run has no decisions.

```sh
python3 scripts/workflow.py --root "$root" status retry-01
python3 scripts/workflow.py --root "$root" check retry-01
```

The example intentionally leaves work open. The checklist records progress. The project's acceptance test establishes whether the fix works.

## What to record

Keep one short row per decision. The helper adds a UTC timestamp. Supply five fields in order.

| Field | Record |
| --- | --- |
| phase | Which stage changed |
| decision | What was done or ruled out |
| why | An observable reason for the choice |
| evidence | A test name, revision, path or other safe reference |
| result | The observed outcome and anything still blocked |

Avoid credentials, private transcripts and sensitive paths even in command arguments. The helper rejects some obvious secret patterns. It cannot recognize every sensitive value. Keep logs private unless the user has explicitly approved sharing them.

## Self-test

Run `python3 scripts/selftest.py` to exercise the helper with disposable inputs. The test uses an isolated temporary directory and no external dependencies.
