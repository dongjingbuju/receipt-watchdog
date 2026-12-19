---
name: Feature or Edge Case / 功能建议或边界案例
about: Propose a small improvement or share a tricky receipt/heartbeat case / 提出小改进或分享典型回执/心跳边界案例
title: "[Feature]: "
labels: enhancement
assignees: ""
---

## Problem or Use Case / 场景与痛点

What multi-agent or job-runner failure mode are you trying to catch?
你在多智能体或任务队列运维中遇到了哪类需要识别的异常场景？

## Proposed Behavior / 期望行为

Describe the desired classification rule, CLI behavior, or test case.
请描述期望的判定规则、命令行行为或测试用例。

## Scope Check / 范围确认

`receipt-watchdog` stays intentionally small and dependency-free: pure signal classification, standard library only, no network calls or process restarts. Does this fit within that scope?
本工具刻意保持极简与零依赖：仅做纯信号分类，仅用 Python 标准库，不联网、不重启进程。该建议是否符合这一边界？

- [ ] Fits pure signal classification / 符合纯信号分类范围
- [ ] Needs discussion / 需要讨论
