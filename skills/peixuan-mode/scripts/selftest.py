"""Exercise the local checklist CLI using only disposable test workspaces."""
from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
CLI = HERE / "workflow.py"
TEMPLATES = HERE.parent / "references" / "workflows.md"


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "runs"
        self.todo = self.root / "demo" / "TODO.md"
        self.log = self.root / "demo" / "decisions.tsv"

    def invoke(self, *args, success=True):
        command = [sys.executable, "-B", str(CLI), "--root", str(self.root), *map(str, args)]
        result = subprocess.run(command, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def start(self, *profiles):
        self.invoke("start", "demo", *profiles, "--goal", "Verify one stored row")

    def test_templates_match_the_checklists(self):
        names = self.invoke("list").split()
        self.assertEqual(len(names), 15)
        self.assertEqual(len(set(names)), len(names))
        expected = [s for s in TEMPLATES.read_text(encoding="utf-8").splitlines()
                    if s.startswith("- [ ] ")]
        actual = self.invoke("plan", *names).splitlines()
        self.assertEqual([s for s in actual if s.startswith("- [ ] ")], expected)
        self.invoke("plan", "unknown", success=False)
        self.invoke("plan", "fix", "fix", success=False)
        self.assertFalse(self.root.exists())

    def test_resume_and_no_overwrite(self):
        self.start("quick")
        self.invoke("tick", "demo", 1)
        self.invoke("tick", "demo", 1)
        self.invoke("add", "demo", "Inspect saved row")
        self.invoke("add", "demo", "Inspect saved row")
        before = self.todo.read_bytes()
        self.invoke("start", "demo", "fix", "--goal", "Other", success=False)
        self.invoke("tick", "demo", 2, 99, success=False)
        self.assertEqual(self.todo.read_bytes(), before)
        status = self.invoke("status", "demo")
        self.assertEqual(status.count("[x]"), 1)
        self.assertEqual(status.count("Inspect saved row"), 1)
        self.invoke("check", "demo", success=False)
        self.invoke("tick", "demo", 2, 3)
        self.assertIn("pending=0", self.invoke("check", "demo"))

    def test_concurrent_updates_and_required_log(self):
        self.start("continuous", "fix")
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(lambda i: self.invoke("tick", "demo", i), range(1, 9)))
        self.assertIn("pending=0", self.invoke("check", "demo", success=False))

        def append(i):
            self.invoke("log", "demo", "test", f"case {i}", "line\nbreak", "a\tb", "done")

        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(append, range(8)))
        with self.log.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.reader(stream, delimiter="\t"))
        self.assertEqual(len(rows), 9)
        self.assertEqual({row[2] for row in rows[1:]}, {f"case {i}" for i in range(8)})
        self.assertTrue(all(len(row) == 6 for row in rows))
        self.assertIn("decisions=8", self.invoke("check", "demo"))

    def test_private_paths(self):
        self.invoke("start", "../outside", "quick", "--goal", "Test", success=False)
        self.assertFalse((self.root.parent / "outside").exists())
        self.start("quick")
        for path in (self.root, self.todo.parent, self.todo, self.log):
            self.assertEqual(stat.S_IMODE(path.stat().st_mode) & 0o077, 0)
        protected = self.root.parent / "protected"
        self.log.rename(protected)
        self.log.symlink_to(protected)
        before = protected.read_bytes()
        self.invoke("log", "demo", "phase", "item", "reason", "test", "ok", success=False)
        self.assertEqual(protected.read_bytes(), before)

    def test_no_sensitive_arguments_or_spreadsheet_formulas_in_logs(self):
        self.start("quick")
        before = self.log.read_bytes()
        self.invoke("log", "demo", "phase", "token=example", "why", "test", "ok", success=False)
        self.assertEqual(self.log.read_bytes(), before)
        self.invoke("log", "demo", "phase", "=1+1", "why", "test", "ok")
        self.assertIn("'=1+1", self.log.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
