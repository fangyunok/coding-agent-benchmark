# 教学标本预约 · loan_desk

[desk](desk/__init__.py) 原有库存查询功能。请在 [inventory.py](desk/inventory.py) 添加整单预约和释放，保留 `from desk import LoanDesk`。题目只考虑单进程内顺序调用。

- `LoanDesk(copies)` 接收标本编号到非负整数库存的映射，持有独立副本。`available(code)` 返回剩余库存，未知编号返回 0。
- `reserve(ticket, picks)` 中单号为字符串，清单为编号字符串列表。重复编号按件累计，成功时扣减全部库存并返回 `True`，之后修改原列表不能影响已预约内容。
- 单号正在使用、空清单、未知编号、库存不足都返回 `False`。失败不改变任何库存，也不能占用单号。
- `release(ticket)` 归还整张有效预约单的库存并返回 `True`，该单号可再次使用。无此有效单时返回 `False`。

```python
from desk import LoanDesk

desk = LoanDesk({"X": 2, "Y": 1})
desk.reserve("p", ["X", "Y", "Y"])  # False
desk.available("X")                  # 2
desk.reserve("p", ["X", "X"])       # True
desk.release("p")                    # True
```

| 检查项 | 验收行为 |
| --- | --- |
| legacy | 旧版库存读取与独立副本 |
| reserve | 重复编号累计和清单副本 |
| conflict | 拒绝冲突单号、空单及库存不足 |
| release | 一次性释放、单号复用与多单并存 |
| atomicity | 任一明细失败后整单无副作用 |
