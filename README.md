# SprintGuard

Deadline slip-risk scoring and day-by-day planning for students, by OYOLO.
Built for SLAY HACKS 2026. Offline, zero-dependency Python CLI plus a
single-file browser demo — no API key, no network, no account.

## Problem

Students miss deadlines because slip risk is invisible until it's too late:
a 10-hour task due in 2 days looks the same on a to-do list as a 1-hour one.

## Features

- **Slip-risk score per task** (`overdue` / `critical` / `high` / `medium` /
  `low` / `done`) from remaining effort vs. real capacity
  (days left × hours/day), with a plain-language reason for every verdict.
- **Estimation-bias calibration**: feed it finished tasks (estimated vs.
  actual hours) and it applies a shrinkage calibration factor (clipped
  0.5–3.0) to every remaining estimate before scoring. Inspectable
  arithmetic, no black box.
- **Next-action coach**: names the single task to start now, and why.
- **Greedy day-by-day plan** that front-loads the riskiest work and never
  exceeds your daily hour budget.
- **JSON in/out** for embedding in a web UI, and a single-file browser demo
  (`index.html`) that runs with no server.

## Quick start

Requires Python 3.10+ (standard library only).

```bash
# Demo with built-in sample tasks
python3 sprint.py --sample --today 2026-12-22

# Your own tasks
python3 sprint.py tasks.json --hours-per-day 4

# With estimation history, JSON output
python3 sprint.py tasks.json --hours-per-day 4 --history history.json --json

# Browser demo: open index.html (no server needed)
```

`tasks.json` is a JSON list of
`{"name": ..., "due": "YYYY-MM-DD", "effort_hours": ..., "done": 0.0–1.0}`
(`done` optional). `history.json` is a JSON list of
`{"estimated_hours": ..., "actual_hours": ...}`.
Without a file argument, tasks are read from stdin.

Sample output (`--sample --today 2026-12-22`, abridged):

```text
[CRITICAL] Course assignment — due 2026-12-24 (2d), 10.0h left: 10.0h left but only ~6h capacity in 2d
[LOW     ] SLAY HACKS submission — due 2026-12-26 (4d), 6.0h left: 4d left, 6.0h remaining
Start now: Course assignment — highest slip risk (critical): ...
Day plan:
  2026-12-22 Course assignment 3.0h
  ...
```

## Tests

```bash
python3 -m pytest -q
```

7 tests in `test_sprint.py` (plain asserts): risk ranking, done tasks,
daily-budget plan, partial progress, calibration learning/clipping, and
next-action recommendation.

Verified 2026-12-26 on Python 3.12.3: **7/7 passed** (run locally with a
plain-assert runner executing each `test_*` function; pytest itself was not
installed in that environment, and `python3 -m unittest discover` does not
collect plain-assert tests).

## Limitations

- Effort estimates are user-supplied; the planner is only as honest as its
  inputs. Calibration helps only if you record actual hours.
- Greedy planning: no task dependencies, fixed calendar events, or
  energy/focus modelling. Capacity is a flat hours-per-day number.
- No calendar sync and no notifications yet — the obvious v2.

## Links

- Devpost: https://devpost.com/software/sprintguard-eo7qc1
- Repository: https://github.com/12Linli/sprintguard

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 OYOLO.
