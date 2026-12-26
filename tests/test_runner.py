import json
import tempfile
import unittest
from pathlib import Path

from museum_bench.checks import TASKS
from museum_bench.runner import ROOT, evaluate, run_check


class HarnessTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.src = self.root / "loan_gaps"
        self.src.mkdir()

    def write(self, source):
        (self.src / "solution.py").write_text(source, encoding="utf-8")

    def single(self, name="empty", timeout=5):
        return run_check(self.src, "loan_gaps", name, timeout)

    def test_missing_task_retains_all_check_ids(self):
        report, checks = evaluate(self.root, "custom")
        self.assertEqual(list(checks), list(TASKS))
        for task_id, task in TASKS.items():
            self.assertEqual(checks[task_id], dict.fromkeys(task.checks, False))
        self.assertTrue(all(not case["passed"] for case in report["cases"]))

    def test_import_error_reported(self):
        self.write("def broken(:")
        passed, reason = self.single()
        self.assertFalse(passed)
        self.assertIn("SyntaxError", reason)

    def test_wrong_value_has_diagnostic(self):
        self.write("def gaps(*args): return []")
        passed, reason = self.single()
        self.assertFalse(passed)
        self.assertIn("预期 [(8, 20)]，实际 []", reason)

    def test_timeout_and_recovery(self):
        self.write("import time\ntime.sleep(30)")
        passed, reason = self.single(timeout=0.5)
        self.assertFalse(passed)
        self.assertIn("超时", reason)
        self.write("def gaps(a, b, loans): return [(a, b)]")
        self.assertEqual(self.single(), (True, ""))

    def test_exit_without_result(self):
        self.write("import os\nos._exit(0)")
        passed, reason = self.single()
        self.assertFalse(passed)
        self.assertIn("未返回有效结果", reason)

    def test_fresh_copy_and_interpreter_per_check(self):
        self.write(
            "from pathlib import Path\n"
            "Path('touched').touch(exist_ok=False)\n"
            "print('submission output')\n"
            "def gaps(a, b, loans): return [(a, b)]\n"
        )
        self.assertEqual(self.single(), (True, ""))
        self.assertEqual(self.single(), (True, ""))
        self.assertFalse((self.src / "touched").exists())

    def test_existing_interfaces_on_starters(self):
        for task_id, check in [
            ("gallery_hours", "weekly"), ("loan_desk", "legacy"), ("label_index", "legacy")
        ]:
            with self.subTest(task=task_id):
                self.assertEqual(
                    run_check(ROOT / "starters" / task_id, task_id, check, 5),
                    (True, ""),
                )


class ReportTests(unittest.TestCase):
    def read(self, name):
        return json.loads((ROOT / "reports" / f"{name}.json").read_text(encoding="utf-8"))

    def test_schema_and_aggregation(self):
        registry = self.read("checks")
        self.assertEqual(set(registry), {"baseline", "candidate"})
        for version, flags in registry.items():
            report = self.read(version)
            self.assertEqual(set(report), {"schema_version", "suite", "version", "cases"})
            self.assertEqual(report["schema_version"], 1)
            self.assertEqual(report["version"], version)
            self.assertEqual(report["suite"], "coding-agent-benchmark")
            self.assertEqual([case["id"] for case in report["cases"]], list(TASKS))
            self.assertEqual(set(flags), set(TASKS))
            for case in report["cases"]:
                self.assertEqual(set(case), {"id", "group", "passed", "detail"})
                task = TASKS[case["id"]]
                checks = flags[case["id"]]
                self.assertEqual(case["group"], task.group)
                self.assertEqual(set(checks), set(task.checks))
                self.assertTrue(all(type(v) is bool for v in checks.values()))
                self.assertIs(case["passed"], all(checks.values()))
                for name, ok in checks.items():
                    if not ok:
                        self.assertIn(name, case["detail"])

    def test_candidate_has_documented_regression(self):
        results = self.read("checks")
        self.assertTrue(results["baseline"]["label_index"]["rebuild"])
        self.assertFalse(results["candidate"]["label_index"]["rebuild"])


if __name__ == "__main__":
    unittest.main()
