# 展区夜场与临时排班 · gallery_hours

现有 [gallery](gallery/__init__.py) 包支持常规日场。请扩展 [hours.py](gallery/hours.py)，保持 `from gallery import is_open` 与原有双参数调用兼容。

```python
is_open(when, weekly, overrides=None) -> bool
```

- `when` 为不含时区的 `datetime`，年份在 2 到 9998 之间。`weekly` 用星期数（周一为 0）映射到一对不含时区的 `time` 对象，缺席的星期默认闭馆。
- `overrides` 可选，以 `date` 为键。指定日期的时间对取代该日的常规排班，值为 `None` 表示该日不开新场。排班按**开场日期**归属，即使今天闭馆，昨晚已开场的夜场仍会持续到约定结束时间。
- 开放时间含开始、不含结束。结束早于开始表示跨至次日。检查今天和昨天的有效排班，两者中任意一组起止相同都抛出 `ValueError`。已被覆盖的原排班无须验证，先完成验证再作开放判断。

```python
from datetime import date, datetime, time
from gallery import is_open

night = {0: (time(21), time(2))}
is_open(datetime(2031, 3, 4, 1), night, {date(2031, 3, 4): None})  # True
is_open(datetime(2031, 3, 4, 2), night)                             # False
```

| 检查项 | 验收行为 |
| --- | --- |
| weekly | 保留原接口、星期查询和边界 |
| override | 临时更改时段或增开场次 |
| closed | 指定单日闭馆 |
| rollover | 跨夜时段同时考虑昨今覆盖规则 |
| invalid | 只验证两日有效排班的起止时间 |
