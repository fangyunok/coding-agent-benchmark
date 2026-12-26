# 多语展签检索 · label_index

[signage](signage/__init__.py) 目前只能按主名称查找一件标本。请扩展 [index.py](signage/index.py) 与 [normalize.py](signage/normalize.py)，保留公开类 `LabelIndex` 和无参数构造方式。

- `rebuild(records)` 接收完整快照，格式为 `dict[str, tuple[str, list[str]]]`。键为标本编号，值为主名称和别名列表。重建后仅可查到本次快照中的内容，空字典清空全部数据。
- 主名称、别名与查询依次做 Unicode NFKC 规范化、`casefold()`、去掉首尾空白并把内部连续空白压成一个半角空格。忽略结果为空的名称和别名。
- `lookup(query)` 只作规范化后的完整匹配。每次返回新列表，内容为所有不重复的命中编号，按 Python 字符串默认升序排列。未命中、空查询或空索引返回 `[]`。

```python
from signage import LabelIndex

index = LabelIndex()
index.rebuild({"Z": ("Elm", ["elm"]), "A": ("Tree", ["ＥＬＭ"])})
index.lookup(" Elm ")  # ["A", "Z"]
index.rebuild({})
index.lookup("elm")    # []
```

| 检查项 | 验收行为 |
| --- | --- |
| legacy | 保留旧版名称精确检索 |
| unicode | 兼容字符、大小写折叠、组合字符和空白 |
| aliases | 支持别名并忽略空文本 |
| collisions | 同名标本去重排序，查询结果不能改写索引 |
| rebuild | 多次重建不留下过期记录 |
