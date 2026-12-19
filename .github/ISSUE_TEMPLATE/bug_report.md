---
name: Bug Report / 问题反馈
about: Report a misclassified receipt, boundary bug, or CLI issue / 反馈回执误判、边界条件 bug 或命令行问题
title: "[Bug]: "
labels: bug
assignees: ""
---

## Summary / 问题描述

A clear description of what went wrong or which receipt state was misjudged.
简述遇到的问题，尤其是被误判的回执或心跳状态。

## Minimal Reproduction / 最小复现用例

Paste a minimal JSON input (with synthetic/redacted data only — no real paths, tokens, or personal info):
请贴出最小 JSON 输入（仅使用虚构/脱敏数据，勿包含真实路径、密钥或个人信息）：

```json
{
  "now": "2030-01-01T10:00:00Z",
  "dispatched_at": "2030-01-01T09:00:00Z",
  "deadline": "2030-01-01T11:00:00Z",
  "heartbeat_at": "2030-01-01T09:50:00Z",
  "receipt_text": "",
  "receipt_mtime": null,
  "stale_runs": 0
}
```

## Expected vs. Actual / 期望结果与实际结果

- **Expected classification / 期望判定**:
- **Actual classification / 实际判定**:
- **Exit code / 退出码**:

## Environment / 运行环境

- Python version / Python 版本 (e.g. 3.11):
- OS / 操作系统 (e.g. Linux, macOS, Windows):
