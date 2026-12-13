"""Pure receipt/heartbeat classification with an explicit caller-supplied clock."""

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime
import json
import math
from pathlib import Path
from typing import Optional


def timestamp(value):
    """Parse an aware ISO timestamp; reject ambiguous local times."""
    if not isinstance(value, str):
        raise ValueError("timestamps must be ISO strings with a timezone")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("invalid ISO timestamp") from None
    if result.utcoffset() is None:
        raise ValueError("timestamps require a timezone")
    return result


@dataclass(frozen=True)
class Observation:
    classification: str
    stale_runs: int
    heartbeat_age_minutes: Optional[float]
    should_alert: bool


def observe(*, now, dispatched_at, deadline, heartbeat_at=None,
            receipt_text="", receipt_modified=None, stale_runs=0,
            stale_minutes=45, grace_minutes=15):
    """Classify one run without I/O. Consecutive stale observations alert at two.

    A completion receipt must end with a standalone DONE line and have been
    modified after dispatch, no later than now. Future heartbeats are rejected.
    Pass the returned stale_runs back on the next observation.
    """
    clock = timestamp(now)
    dispatched = timestamp(dispatched_at)
    due = timestamp(deadline)
    if dispatched > clock or due < dispatched:
        raise ValueError("invalid dispatch/deadline order")
    if isinstance(stale_runs, bool) or not isinstance(stale_runs, int) or stale_runs < 0:
        raise ValueError("stale_runs must be a nonnegative integer")
    for value in (stale_minutes, grace_minutes):
        try:
            valid = (not isinstance(value, bool) and isinstance(value, (float, int))
                     and math.isfinite(value) and 0 <= value <= 1_000_000_000)
        except OverflowError:
            valid = False
        if not valid:
            raise ValueError("thresholds must be between zero and one billion minutes")
    if not isinstance(receipt_text, str):
        raise ValueError("receipt_text must be text")
    heartbeat = timestamp(heartbeat_at) if heartbeat_at is not None else None
    modified = timestamp(receipt_modified) if receipt_modified is not None else None
    if heartbeat is not None and heartbeat > clock:
        raise ValueError("heartbeat cannot be in the future")
    if modified is not None and modified > clock:
        raise ValueError("receipt cannot be in the future")
    age = None
    if heartbeat is not None and heartbeat >= dispatched:
        age = (clock - heartbeat).total_seconds() / 60
    lines = receipt_text.strip().splitlines()
    complete = bool(lines) and lines[-1].strip() == "DONE"
    fresh = modified is not None and modified > dispatched
    consecutive = 0
    if complete and fresh:
        kind = "DELIVERED"
    elif (clock - due).total_seconds() / 60 > grace_minutes:
        kind = "OVERDUE"
    elif clock >= due:
        kind = "DEADLINE_GRACE"
    elif age is None or age > stale_minutes:
        kind = "STALE"
        consecutive = stale_runs + 1
    else:
        kind = "HEALTHY"
    return Observation(kind, consecutive, age,
                       kind == "OVERDUE" or (kind == "STALE" and consecutive >= 2))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON object of observation arguments")
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("input must be a JSON object")
        result = observe(**data)
    except (OSError, UnicodeError, ValueError, TypeError, OverflowError):
        # Avoid echoing input values or local filesystem details on errors.
        parser.exit(2, "Invalid input: check JSON fields, timestamps and thresholds.\n")
    print(json.dumps(asdict(result), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
