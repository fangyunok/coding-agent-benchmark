# Coding Agent Benchmark · 城市自然博物馆

六道原创 Python 编程任务，把“按需求实现函数”和“改已有仓库时保留旧行为”分开评测。三道从函数签名起步，三道从可导入的小型 Python 包起步。每道题有 5 项公开检查，运行提交代码后逐项判定。

这里评估一次提交最终呈现的程序行为。仓库随附三套为演示编写的代码，全部使用虚构的博物馆业务与样例。它们不代表任何模型的实测表现。运行时无需 API 密钥、联网服务或第三方依赖。

## 快速运行

在仓库根目录使用 Python 3.11 或更高版本。先验证参考解，再查看一个候选提交引入的回归。

```bash
python -m museum_bench run --submission reference
python -m museum_bench run --submission candidate --task label_index
```

第二条命令会返回退出码 1，并定位到重建索引后依然能查到旧标本的行为。

```text
FAIL  label_index      4/5 项检查通过。rebuild — AssertionError 预期 []，实际 ['1']
candidate  共 0/1 题通过
```

## 任务目录

每份任务说明包含输入约束、边界和检查清单。三道仓库修改题已有可运行接口，测试会继续检查原有功能。

| 题号与说明 | 类型 | 交付目标 |
| --- | --- | --- |
| [loan_gaps](starters/loan_gaps/README.md) | greenfield | 计算乱序借展记录之间的连续空档 |
| [visit_peaks](starters/visit_peaks/README.md) | greenfield | 返回全部并列客流峰值，合并交接时段 |
| [tray_batches](starters/tray_batches/README.md) | greenfield | 按重量与件数限制依序分盘 |
| [gallery_hours](starters/gallery_hours/README.md) | repository | 扩展日场查询，处理夜场与单日覆盖 |
| [label_index](starters/label_index/README.md) | repository | 支持多语别名、同名去重和完整重建 |
| [loan_desk](starters/loan_desk/README.md) | repository | 支持整单预约、失败回滚与释放 |

## 评测自己的提交

**只执行已审阅且可信的代码。** 每项检查都将该题的 Python 源码复制到新的临时工作目录，启动独立解释器，并设置单项超时。该机制有助于避免普通文件写入、模块缓存和全局变量污染下一项检查。子进程仍拥有当前账户的访问权限，可访问文件、网络及环境变量。这里没有安全沙箱，也不限制内存或收回衍生进程。

可用下面的命令将起始项目复制到本地忽略目录。目标目录应尚未存在。

```bash
python -c "import shutil; shutil.copytree('starters', 'my_submission')"
```

把需要评测的单题目录及其说明交给编程助手，完成后审阅代码，再运行评测。提交根目录的下一层必须是题号，如 `my_submission/visit_peaks/solution.py` 或 `my_submission/loan_desk/desk/__init__.py`。运行时只复制题目目录内的 `.py` 文件，请将实现和辅助模块放在对应目录下。

```bash
python -m museum_bench run --submission my_submission --task visit_peaks
python -m museum_bench run --submission my_submission --timeout 8
python -m museum_bench run --submission my_submission --json
```

- `--submission` 支持本地目录或内置的 `baseline`、`candidate`、`reference`。目录提交在 JSON 中标记为 `custom`。
- 不传 `--task` 时评测全部六题。缺失模块会得到完整的失败记录。单项默认超时 5 秒，包含解释器启动、模块导入和检查执行。
- `run` 全部通过返回 0，存在检查失败返回 1，命令行参数错误返回 2。提交程序的标准输出和错误输出会被丢弃，报告保留检查名、断言差异、异常摘要、进程退出或超时原因。
- 测试与参考解均公开。比较编程助手时，建议只提供同一份起始项目，记录各自的任务说明、轮次和运行环境。样本规模小，适合检查功能与回归，无法推断通用编程能力。

## 如何读分数

每项检查可能包含多次调用和多条断言，任一断言失败即判该项失败。每题必须通过全部 5 项。整题通过率的分母是题数，检查通过率的分母是检查项数。两种指标能揭示不同的问题。

| 代码 | 从零实现 | 修改已有仓库 | 整题通过 | 检查通过 |
| --- | --- | --- | --- | --- |
| [baseline](submissions/baseline) | 1/3 | 1/3 | 2/6 | 24/30 |
| [candidate](submissions/candidate) | 3/3 | 2/3 | 5/6 | 29/30 |
| [reference](submissions/reference) | 3/3 | 3/3 | 6/6 | 30/30 |

候选版修复了 6 项检查，新增 1 项回归。以多语展签为例，候选版通过了 Unicode 和同名检索，却在 [重建索引](submissions/candidate/label_index/signage/index.py) 时用 `update` 合并新快照，旧键仍留在字典里。[参考解](submissions/reference/label_index/signage/index.py) 每次替换整个索引。这道题在两版中都未整题通过，逐项对比才看得出改动得失。

## 报告与复现

```bash
python -m unittest discover -s tests -v
python -m museum_bench run --submission reference
python -m museum_bench export --check
```

`export --check` 会实际重跑两份示例代码，与已有报告逐文件核对。若缺少报告或结果变化，返回退出码 1，保留现有文件。需要更新报告时运行 `python -m museum_bench export`。报告省略耗时、日期和临时路径等运行元数据。

| 文件 | 结构 |
| --- | --- |
| [baseline.json](reports/baseline.json) 和 [candidate.json](reports/candidate.json) | 顶层含 `schema_version`、`suite`、`version`、`cases`。每题一行，含 `id`、`group`、`passed`、`detail` |
| [checks.json](reports/checks.json) | 按版本、题号、检查项三层键索引布尔结果，例如 `candidate → label_index → rebuild` 为 `false` |

[公开断言与题目注册表](museum_bench/checks.py) 是全部检查项的定义来源。[执行器](museum_bench/runner.py) 负责复制、限时和汇总。[CI](.github/workflows/ci.yml) 在 Python 3.11、3.12 和 3.13 上运行测试、参考解和报告复核，不上传提交代码或评测产物。

## 放在一起复核

同一份 [逐项检查结果](reports/checks.json) 交给 [评分引擎](https://github.com/fangyunok/rubric-evaluation-engine) 后，可以比较按项等权与关键项拦截的区别。两份平台格式的结果也可以导入 [Eval Platform](https://github.com/fangyunok/eval-platform)，或下载[五组离线实验](https://github.com/fangyunok/evaluation-quality-control/raw/refs/heads/main/reports/explorer.html)逐项查看。
