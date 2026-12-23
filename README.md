# SprintGuard — SLAY HACKS candidate (OYOLO, solo)

SLAY HACKS 2026: $4,500 cash (Grand $2,000 / Runner-Up $1,200 / 3rd $800 /
Best Beginner $500), joined solo 2026-12-21. Devpost system deadline
Dec 25 17:00 EST = 2026-12-26 06:00 CST (official page event window
2026-11-07 to 2026-12-25T17:00-05:00; page body text still says Dec 7 —
the system deadline governs, plan to Dec 26 06:00 CST, verified 2026-12-23
at https://slayy-hacks.devpost.com/). Theme: "Build Bold. Think Beyond.
Create with AI" — original AI project solving a real problem; areas include
education/productivity/intelligent agents/responsible AI. Judging (page):
Innovation 25 / Technical 25 / Impact 20 / AI integration & responsible
use 15 / UX & presentation 15 (a second rubric on the page weights
30/30/20/20). Submit: name+overview, problem+solution, AI implementation,
working demo, screenshots, source repo, 2-4 min video. Students only,
age of majority, solo or team.

## Problem
Students miss deadlines because slip risk is invisible until it's too late:
a 10-hour task due in 2 days looks the same on a to-do list as a 1-hour one.

## What it does
- Scores each task's slip risk (`overdue/critical/high/medium/low/done`)
  from remaining effort vs. real capacity (days left × hours/day), with a
  plain-language reason for every verdict.
- **Learns your estimation bias**: feed it finished tasks
  (`--history history.json` with estimated vs actual hours) and it applies a
  shrinkage calibration factor (clipped 0.5-3.0) to every remaining estimate
  before scoring — the inspectable ML core, no black box, no API key.
- **Next-action coach**: names the single task to start now and why.
- Emits a greedy day-by-day plan that front-loads the riskiest work and
  never exceeds your daily budget.
- Single-file browser demo (`index.html`, same engine) for judges.
- Offline, zero-dependency Python CLI; JSON in/out for embedding in a web UI.

## Run
```bash
python3 sprint.py --sample --today 2026-12-22
python3 sprint.py tasks.json --hours-per-day 4 --history history.json --json
# browser demo: open index.html (no server needed)
python3 -m pytest -q   # or: python3 -m unittest discover (tests are plain asserts)
```

## Honest limits
Effort estimates are user-supplied; the planner is only as honest as its
inputs. No calendar sync, no notifications yet — those are the obvious v2.

## Still needed before submit
- [x] Verify SLAY HACKS theme/required fields on Devpost (done 2026-12-23, see above)
- [ ] Public repo + demo video + screenshots
- [ ] Devpost form submit before 2026-12-26 06:00 CST with buffer
