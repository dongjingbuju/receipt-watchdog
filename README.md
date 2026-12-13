# Receipt Watchdog

A small, dependency-free Python utility that classifies a task from its receipt,
heartbeat and deadline. It returns a decision; your application chooses what to
log or alert. It never contacts a service or restarts a process.

中文摘要：这是一个零第三方依赖的任务回执与心跳检查工具。根据调用者提供的时间、
派发时间、截止时间、心跳及回执，判断任务是否健康、心跳过期、处于宽限期、
超时或已交付。它只返回判断结果，便于接入自己的任务队列或自动化系统。

## Why / 为什么

Old receipts must not complete a new run. A STARTED note must not count as a
finished task. Missing heartbeats should be distinguishable from missed
completion deadlines. This module makes those rules explicit and testable with
an injected clock, without requiring a dashboard, server or scheduler.

旧回执不能关闭新任务，STARTED 不能当作完成，心跳过期与任务超时也应分别处理。
通过显式传入时钟，可以在没有服务器或调度器的情况下测试这些边界。

## Install / 安装

Requires Python 3.9 or later. Copy `receipt_watchdog.py` into your project, or
run it directly from this repository. No package installation is required.

需要 Python 3.9 或更新版本。复制单个模块到项目中，或直接在仓库目录运行即可。

## Usage / 用法

From the repository root / 在仓库根目录运行：

```sh
python receipt_watchdog.py examples/healthy.json
python receipt_watchdog.py examples/delivered.json
python -B -m unittest discover -s tests -v
```

The first example prints / 第一个示例输出：

```json
{"classification": "HEALTHY", "heartbeat_age_minutes": 10.0, "should_alert": false, "stale_runs": 0}
```

As a library / 作为模块调用：

```python
from receipt_watchdog import observe

result = observe(
    now="2030-01-01T10:00:00Z",
    dispatched_at="2030-01-01T09:00:00Z",
    deadline="2030-01-01T11:00:00Z",
    heartbeat_at="2030-01-01T09:50:00Z",
)
print(result.classification)
```

All timestamps must include a timezone. `now`, `dispatched_at` and `deadline`
are required; other arguments are optional. `receipt_modified` is the timestamp
of the receipt supplied by the caller, not a filesystem lookup performed by the
module. `receipt_text` defaults to empty, `stale_runs` to zero, `stale_minutes`
to 45 and `grace_minutes` to 15. The caller owns trustworthy timestamps and
persists the returned `stale_runs` between observations.

所有时间戳必须包含时区。调用者提供可信的回执内容、修改时间并保存连续过期次数；
模块本身不会读取回执文件或自动获取当前时间。

## Rules / 判断规则

Rules are evaluated in this order / 按以下顺序判断：

1. `DELIVERED`: the last nonempty line is exactly `DONE` and the receipt was
   modified strictly after dispatch. Delivery takes precedence over a missed deadline.
2. `OVERDUE`: now is strictly more than the grace period after the deadline.
3. `DEADLINE_GRACE`: now is at the deadline or within its grace period.
4. `STALE`: before the deadline, heartbeat is missing, predates dispatch or is
   strictly older than the stale threshold.
5. `HEALTHY`: none of the above.

`should_alert` is true for `OVERDUE`, or on the second and later consecutive
`STALE` observations. Every other state resets `stale_runs` to zero. The stale
count measures observations, not elapsed duration. Future receipts/heartbeats,
naive timestamps, thresholds outside zero to one billion minutes (inclusive),
nonfinite thresholds and invalid dispatch order raise `ValueError`.
Invalid CLI input exits 2 with a generic error; successful
classification exits 0 even if the decision recommends an alert.

回执最后一个非空行必须为 DONE，且修改时间必须晚于本次派发。超时和连续两次心跳
过期会建议告警；其他状态重置连续次数。未来时间、无时区时间及非法阈值会报错。
命令行成功返回判断时退出码为 0，输入非法时为 2。

## Scope / 范围

This is a fresh, generic implementation of receipt/heartbeat decision concepts
from local task watchdog tooling. It includes synthetic examples only. It does
not include service clients, deployment code, automatic recovery, task records,
private configuration or research data. Integrations should serialize updates
for each task so concurrent observers do not lose the stale counter.

这是从任务监控实践中整理的通用判断逻辑；示例均为虚构数据。实际接入时，同一任务
的观察结果应按顺序更新，避免并发覆盖计数。此工具不验证回执内容的真实性。

MIT licensed. See `LICENSE`.
