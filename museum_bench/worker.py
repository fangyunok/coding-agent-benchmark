"""Execute one public check. This process still has the caller's permissions."""

import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checks import TASKS  # noqa: E402


def main():
    task_id, name, result_file = sys.argv[1:]
    task = TASKS[task_id]
    sys.path.insert(0, str(Path.cwd()))
    try:
        submission = importlib.import_module(task.module)
        task.checks[name](submission)
    except BaseException as exc:
        summary = " ".join(str(exc).split())
        reason = (type(exc).__name__ + (" " + summary if summary else ""))[:300]
        status = {"passed": False, "detail": reason}
    else:
        status = {"passed": True, "detail": ""}
    Path(result_file).write_text(json.dumps(status), encoding="utf-8")


if __name__ == "__main__":
    main()
