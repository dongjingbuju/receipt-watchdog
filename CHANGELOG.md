# Changelog

All notable changes are recorded here, honestly and in order.

## 2026-12-15
- Initial public release: receipt/heartbeat classifier with five states
  (HEALTHY, STALE, DEADLINE_GRACE, OVERDUE, DELIVERED), 10 tests, MIT.
- README rewritten: pain-point opening, 30-second quickstart, five-state
  table, bilingual scope-and-limits section.
- Added GitHub Actions CI running the test suite on Python 3.9/3.11/3.13.

## Known limits
- Does not verify that receipt contents are truthful; it judges the signals
  the caller supplies. Not on PyPI yet.
