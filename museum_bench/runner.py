"""Run trusted Python source trees in independent temporary working directories."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .checks import TASKS


ROOT = Path(__file__).resolve().parents[1]
WORKER = Path(__file__).resolve().with_name("worker.py")
VERSIONS = ("baseline", "candidate", "reference")
SKIP = {".git", ".venv", "__pycache__", ".tox", "venv"}


def copy_sources(source, destination):
    destination.mkdir()
    for folder, dirs, files in os.walk(source):
        dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
        for name in files:
            if name.endswith(".py"):
                src = Path(folder, name)
                dst = destination / src.relative_to(source)
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)


def run_check(source, task_id, name, timeout):
    task = TASKS[task_id]
    module = source / task.module
    if not (module.with_suffix(".py").is_file() or (module / "__init__.py").is_file()):
        return False, f"缺少提交模块 {task_id}/{task.module}"

    with tempfile.TemporaryDirectory(prefix="museum-") as tmp:
        cwd = Path(tmp) / "src"
        result = Path(tmp) / "result.json"
        copy_sources(source, cwd)
        try:
            completed = subprocess.run(
                [sys.executable, "-I", "-B", "-X", "utf8", str(WORKER),
                 task_id, name, str(result)],
                cwd=cwd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return False, f"超时（{timeout:g} 秒）"
        if completed.returncode != 0:
            return False, f"子进程退出码 {completed.returncode}"
        try:
            data = json.loads(result.read_text(encoding="utf-8"))
            if type(data["passed"]) is bool and isinstance(data["detail"], str):
                return data["passed"], data["detail"]
        except (OSError, ValueError, KeyError, TypeError):
            pass
        return False, "子进程未返回有效结果"


def evaluate(root, version, task_ids=None, timeout=5.0):
    cases = []
    checks = {}
    for task_id in TASKS if task_ids is None else task_ids:
        task = TASKS[task_id]
        flags = checks[task_id] = {}
        failures = []
        for name in task.checks:
            passed, detail = run_check(root / task_id, task_id, name, timeout)
            flags[name] = passed
            if not passed:
                failures.append(f"{name} — {detail}")
        summary = f"{sum(flags.values())}/{len(flags)} 项检查通过"
        cases.append({
            "id": task_id,
            "group": task.group,
            "passed": all(flags.values()),
            "detail": "。".join([summary, *failures]),
        })
    report = {
        "schema_version": 1,
        "suite": "coding-agent-benchmark",
        "version": version,
        "cases": cases,
    }
    return report, checks


def encode(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def export(directory, verify=False):
    reports, checks = {}, {}
    for version in ("baseline", "candidate"):
        reports[version], checks[version] = evaluate(ROOT / "submissions" / version, version)
    reports["checks"] = checks

    if not verify:
        directory.mkdir(parents=True, exist_ok=True)
    changed = []
    for name, data in reports.items():
        path = directory / f"{name}.json"
        actual = encode(data)
        if verify:
            if not path.is_file() or path.read_text(encoding="utf-8") != actual:
                changed.append(path.name)
        else:
            path.write_text(actual, encoding="utf-8", newline="\n")
    return changed
