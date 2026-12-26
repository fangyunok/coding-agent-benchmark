"""Command-line interface for the museum coding benchmark."""

import argparse
import math
from pathlib import Path

from .checks import TASKS
from .runner import ROOT, VERSIONS, encode, evaluate, export


def main(argv=None):
    parser = argparse.ArgumentParser(description="城市自然博物馆编程任务评测")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="执行可信的本地 Python 提交")
    run.add_argument("--submission", required=True, help="baseline、candidate、reference 或提交根目录")
    run.add_argument("--task", choices=TASKS, help="只执行指定题号")
    run.add_argument("--timeout", type=float, default=5.0, help="每一检查项的秒数，默认 5")
    run.add_argument("--json", action="store_true", help="将平台报告写到标准输出")
    save = commands.add_parser("export", help="执行基线和候选提交，写入 reports 目录")
    save.add_argument("--check", action="store_true", help="只核对报告，不写文件")
    args = parser.parse_args(argv)

    if args.command == "export":
        changes = export(ROOT / "reports", verify=args.check)
        if changes:
            print("以下报告缺失或与重新执行结果不一致", ", ".join(changes))
            return 1
        print("三个报告与实际执行结果一致" if args.check else "已更新 reports 下的三个报告")
        return 0

    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout 需要正的有限秒数")
    if args.submission in VERSIONS:
        version = args.submission
        root = ROOT / "submissions" / version
    else:
        version = "custom"
        root = Path(args.submission).resolve()
    if not root.is_dir():
        parser.error(f"提交根目录不存在 {root}")
    tasks = [args.task] if args.task else None
    report, _ = evaluate(root, version, tasks, args.timeout)
    passed = sum(case["passed"] for case in report["cases"])
    total = len(report["cases"])
    if args.json:
        print(encode(report), end="")
    else:
        for case in report["cases"]:
            status = "PASS" if case["passed"] else "FAIL"
            print(f"{status}  {case['id']:<16} {case['detail']}")
        print(f"{version}  共 {passed}/{total} 题通过")
    return int(passed != total)


if __name__ == "__main__":
    raise SystemExit(main())
