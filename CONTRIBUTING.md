# Contributing / 贡献指南

Thanks for your interest in **Receipt Watchdog**. Issues, edge-case receipts, and small, focused pull requests are welcome.

感谢关注 **Receipt Watchdog**。欢迎提交 issue、被误判的回执边界案例，以及小而聚焦的 PR。

## Scope and Design Principles / 范围与设计原则

Before opening a PR, please keep the project's core boundaries in mind:

提交 PR 前请先对齐项目的核心边界：

1. **Standard library only / 零第三方依赖**：Python 3.9+ standard library only; no runtime dependencies.
2. **Pure classification / 纯判定逻辑**：`observe()` judges caller-supplied signals and returns a deterministic result. It must not read files on its own, call system clocks internally, make network requests, or restart processes.
3. **Explicit edge cases / 边界显式化**：Every rule change or bug fix should come with a deterministic unit test covering the exact boundary condition.
4. **Sanitized examples / 脱敏示例**：Never include real machine paths, credentials, hostnames, emails, or private operational records in issues, fixtures, or tests. Use synthetic data only.

## Local Development and Testing / 本地开发与测试

Run the test suite and smoke checks from the repository root:

在仓库根目录运行单元测试与示例自检：

```bash
python -B -m unittest discover -s tests -v
python -B receipt_watchdog.py examples/healthy.json
python -B receipt_watchdog.py examples/delivered.json
```

All tests must pass with zero warnings or failures on Python 3.9+.

## Submitting Changes / 提交变更

1. Open an issue first for rule or API changes so the behavior can be agreed on before writing code.
2. Keep pull requests small and focused on one bug fix, test case, or doc improvement.
3. Add or update unit tests in `tests/test_watchdog.py` for any code change.
4. Update `README.md` (both English and Chinese sections) and `CHANGELOG.md` if user-facing behavior changes.

1. 涉及判定规则或 API 调整时，建议先开 issue 讨论对齐。
2. PR 尽量保持小而聚焦，每次只解决一个问题或补充一类边界测试。
3. 代码改动需同步在 `tests/test_watchdog.py` 中补充或更新对应测试。
4. 若影响对外行为，请同步更新 `README.md`（中英双语）与 `CHANGELOG.md`。

## License / 许可证

By contributing, you agree that your contributions will be licensed under the repository's MIT License (`LICENSE`).

提交贡献即表示你同意将贡献内容按本仓库的 MIT 许可证（`LICENSE`）发布。
