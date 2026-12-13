import contextlib
import io
from dataclasses import asdict
import unittest

from receipt_watchdog import main, observe


class WatchdogTests(unittest.TestCase):
    def check(self, **changes):
        args = dict(now="2030-01-01T10:00:00Z",
                    dispatched_at="2030-01-01T09:00:00Z",
                    deadline="2030-01-01T11:00:00Z",
                    heartbeat_at="2030-01-01T09:50:00Z")
        args.update(changes)
        return observe(**args)

    def test_healthy(self):
        self.assertEqual(asdict(self.check()), dict(classification="HEALTHY",
                         stale_runs=0, heartbeat_age_minutes=10, should_alert=False))

    def test_completion_requires_exact_last_line(self):
        for text in ("STARTED", "notes", "UNDONE", "DONE\nmore"):
            with self.subTest(text=text):
                self.assertEqual(self.check(receipt_text=text,
                    receipt_modified="2030-01-01T09:30:00Z").classification, "HEALTHY")
        self.assertEqual(self.check(receipt_text="result\r\nDONE\r\n",
            receipt_modified="2030-01-01T09:30:00Z").classification, "DELIVERED")

    def test_old_or_undated_receipt_cannot_complete(self):
        for modified in (None, "2030-01-01T08:59:00Z", "2030-01-01T09:00:00Z"):
            self.assertEqual(self.check(receipt_text="DONE", receipt_modified=modified).classification, "HEALTHY")

    def test_stale_boundary_and_consecutive_alert(self):
        self.assertEqual(self.check(heartbeat_at="2030-01-01T09:15:00Z").classification, "HEALTHY")
        first = self.check(heartbeat_at="2030-01-01T09:14:59Z")
        self.assertEqual(first.classification, "STALE")
        self.assertFalse(first.should_alert)
        self.assertTrue(self.check(heartbeat_at=None, stale_runs=first.stale_runs).should_alert)
        self.assertEqual(self.check(stale_runs=7).stale_runs, 0)

    def test_previous_dispatch_heartbeat_is_missing(self):
        result = self.check(heartbeat_at="2030-01-01T08:59:00Z")
        self.assertEqual(result.classification, "STALE")
        self.assertIsNone(result.heartbeat_age_minutes)

    def test_deadline_and_grace_boundaries(self):
        for now in ("2030-01-01T11:00:00Z", "2030-01-01T11:15:00Z"):
            self.assertEqual(self.check(now=now).classification, "DEADLINE_GRACE")
        self.assertTrue(self.check(now="2030-01-01T11:15:01Z").should_alert)
        self.assertEqual(self.check(now="2030-01-01T12:00:00Z", receipt_text="DONE",
            receipt_modified="2030-01-01T11:30:00Z").classification, "DELIVERED")

    def test_offsets_represent_same_instant(self):
        self.assertEqual(self.check(heartbeat_at="2030-01-01T10:50:00+01:00").heartbeat_age_minutes, 10)

    def test_invalid_inputs(self):
        cases = [dict(now="bad"), dict(now="2030-01-01T10:00:00"),
                 dict(dispatched_at="2030-01-01T12:00:00Z"),
                 dict(deadline="2030-01-01T08:00:00Z"),
                 dict(heartbeat_at="2030-01-01T10:00:01Z"),
                 dict(receipt_modified="2030-01-01T10:00:01Z"),
                 dict(stale_minutes=-1), dict(grace_minutes=float("inf")),
                 dict(stale_minutes=float("nan")), dict(grace_minutes=10**1000),
                 dict(grace_minutes=1_000_000_001), dict(stale_runs=True),
                 dict(stale_runs=-1), dict(stale_runs=1.5), dict(receipt_text=None)]
        for changes in cases:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.check(**changes)

    def test_cli_example(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(main(["examples/healthy.json"]), 0)
        self.assertIn('"classification": "HEALTHY"', output.getvalue())

    def test_cli_missing_file_is_redacted(self):
        output = io.StringIO()
        with contextlib.redirect_stderr(output), self.assertRaises(SystemExit) as caught:
            main(["missing-input.json"])
        self.assertEqual(caught.exception.code, 2)
        self.assertNotIn("missing-input", output.getvalue())


if __name__ == "__main__":
    unittest.main()
