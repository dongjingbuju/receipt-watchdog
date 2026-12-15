# Receipt Watchdog

**Your agent said "done." Was it?**

Multi-agent systems fail quietly: a worker reports completion but produced
nothing, a process stays alive but stopped moving, a receipt says STARTED
and never gets a second line. Receipt Watchdog is a small, dependency-free
Python module that classifies a task from its receipt, heartbeat and
deadline — so "done", "stalled" and "fake-dead" stop looking the same.

中文摘要：智能体说"做完了"，到底是真做完、卡住了、还是假死？这是一个零第三方依赖的
任务回执与心跳判断工具：根据调用者提供的时间、派发时间、截止时间、心跳及回执，给出
明确分类，便于接入自己的任务队列或自动化系统。它只返回判断结果，不联系任何服务、
不重启任何进程。

## Try it in 30 seconds / 30 秒上手

Requires Python 3.9 or later. No package installation — copy
`receipt_watchdog.py` into your project, or run it from this repository:

```bash
python receipt_watchdog.py examples/healthy.json
# {"classification": "HEALTHY", "heartbeat_age_minutes": 10.0, "should_alert": false, "stale_runs": 0}

python receipt_watchdog.py examples/delivered.json
python -B -m unittest discover -s tests -v
```

需要 Python 3.9 或更新版本。无需安装：复制单个模块到项目中，或在仓库目录直接运行。

## What it decides / 五类判定

Rules are evaluated in this order / 按以下顺序判断：

| Classification | Meaning |
|---|---|
| `DELIVERED` | Last nonempty receipt line is exactly `DONE`, modified strictly after dispatch. Takes precedence over a missed deadline. |
| `OVERDUE` | Now is strictly more than the grace period past the deadline. |
| `DEADLINE_GRACE` | At the deadline, or within its grace period. |
| `STALE` | Before the deadline, but heartbeat is missing, predates dispatch, or is strictly older than the stale threshold. |
| `HEALTHY` | None of the above. |

`should_alert` is true for `OVERDUE`, or on the second and later consecutive
`STALE` observations; every other state resets `stale_runs` to zero. The
stale count measures observations, not elapsed duration.

旧回执不能关闭新任务，STARTED 不能当作完成，心跳过期与任务超时分别处理。
超时、或连续两次心跳过期时建议告警；其他状态重置连续计数。

## Use as a library / 作为模块调用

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

All timestamps must include a timezone. `now`, `dispatched_at` and
`deadline` are required; the rest are optional (`receipt_text` defaults to
empty, `stale_runs` to zero, `stale_minutes` to 45, `grace_minutes` to 15).
Future receipts/heartbeats, naive timestamps, and invalid thresholds or
dispatch order raise `ValueError`. Invalid CLI input exits 2; a successful
classification exits 0 even when it recommends an alert.

所有时间戳必须包含时区。未来时间、无时区时间及非法阈值会报错；命令行成功返回
判断时退出码为 0，输入非法时为 2。

## Scope and limits / 范围与局限

Read this before you rely on it:

- It judges signals you supply. It does **not** verify that a receipt's
  contents are truthful, read receipt files, fetch the current time, contact
  a service, or restart anything. The caller owns trustworthy timestamps
  and persists the returned `stale_runs` between observations.
- Examples are synthetic. There are no service clients, deployment code,
  automatic recovery, task records, or private configuration in this repo.
- Serialize observations per task, so concurrent observers do not lose the
  stale counter.

请先看清局限：本工具只判断调用者提供的信号，**不验证回执内容的真实性**，不读回执
文件、不自动获取当前时间、不联系服务、不做自动恢复。示例均为虚构数据。同一任务的
观察结果应按顺序更新，避免并发覆盖计数。

## Maintenance / 维护

This tool is extracted from a real multi-agent operations setup, and that
setup is its first user: problems found in daily use become test cases,
fixes ship as small releases, and changes are recorded honestly. Issues and
edge cases are welcome — especially receipts that were misjudged.

本工具来自真实的多智能体运维实践，那套系统就是它的第一个用户：日常用出的问题
转成测试用例，修复以小版本发布，变更如实记录。欢迎提 issue，尤其是被误判的回执案例。

MIT licensed. See `LICENSE`.
