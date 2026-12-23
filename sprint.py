#!/usr/bin/env python3
"""SprintGuard — offline deadline-risk planner (SLAY HACKS candidate, OYOLO).

Built 2026-12-22. Students miss deadlines not from laziness but from invisible
risk: a big task, a near deadline, and no start date. SprintGuard scores each
task's slip risk from effort vs. time left, then emits a day-by-day plan that
front-loads the riskiest work. Zero dependencies, no network, no account.
"""
from __future__ import annotations
import argparse, json, sys
from dataclasses import dataclass
from datetime import date, timedelta

@dataclass
class Task:
    name: str; due: date; effort_hours: float; done: float = 0.0  # done: 0..1
    @property
    def remaining(self) -> float:
        return round(self.effort_hours * (1 - min(max(self.done, 0), 1)), 2)
    def risk(self, today: date, hours_per_day: float = 3.0, calibration: float = 1.0) -> dict:
        days = (self.due - today).days
        capacity = max(days, 0) * hours_per_day
        # Calibrated remaining effort: learned from the user's own estimate
        # history (see calibrate()); 1.0 = trust estimates as given.
        remaining = round(self.remaining * calibration, 2)
        if remaining <= 0:
            level, why = "done", "no work remaining"
        elif days < 0:
            level, why = "overdue", f"{-days}d past due, {remaining}h left"
        elif capacity <= 0 or remaining > capacity:
            level, why = "critical", f"{remaining}h left but only ~{capacity:.0f}h capacity in {days}d"
        elif remaining > capacity * 0.6:
            level, why = "high", f"{remaining}h fills >60% of remaining capacity"
        elif days <= 2:
            level, why = "medium", f"due in {days}d"
        else:
            level, why = "low", f"{days}d left, {remaining}h remaining"
        return {"name": self.name, "due": self.due.isoformat(), "days_left": days,
                "remaining_hours": remaining, "estimated_hours": self.remaining, "risk": level, "why": why}

ORDER = {"overdue": 0, "critical": 1, "high": 2, "medium": 3, "low": 4, "done": 5}

def plan(tasks: list[Task], today: date, hours_per_day: float = 3.0, calibration: float = 1.0) -> dict:
    scored = sorted((t.risk(today, hours_per_day, calibration) for t in tasks),
                    key=lambda r: (ORDER[r["risk"]], r["due"]))
    # Greedy day plan: riskiest first, fill each day up to hours_per_day.
    queue = [(r["name"], r["remaining_hours"]) for r in scored if r["remaining_hours"] > 0]
    days, day, budget = [], today, hours_per_day
    while queue and len(days) < 60:
        today_items = []
        while queue and budget > 0:
            name, hrs = queue[0]
            take = min(hrs, budget)
            today_items.append({"task": name, "hours": round(take, 2)})
            budget -= take
            queue = queue[1:] if take >= hrs else [(name, round(hrs - take, 2))] + queue[1:]
        days.append({"date": day.isoformat(), "items": today_items})
        day += timedelta(days=1); budget = hours_per_day
    return {"today": today.isoformat(), "hours_per_day": hours_per_day, "calibration": calibration,
            "next_action": recommend(scored),
            "tasks_by_risk": scored, "day_plan": days}

def calibrate(history: list[dict]) -> dict:
    """Learn an effort-estimate correction from finished tasks (2026-12-23).

    This is the AI/ML core, kept honest and inspectable: a shrinkage
    estimator over the user's own (estimated, actual) pairs. Students
    systematically underestimate, so raw estimates make every deadline look
    safer than it is. Factor = (sum actual + 2h prior) / (sum estimated +
    2h prior), clipped to [0.5, 3.0] so one outlier cannot wreck the plan.
    No history -> factor 1.0 (trust estimates), never an invented number.
    """
    pairs = [(float(h["estimated_hours"]), float(h["actual_hours"])) for h in history
             if float(h.get("estimated_hours", 0)) > 0 and float(h.get("actual_hours", 0)) >= 0]
    if not pairs:
        return {"factor": 1.0, "samples": 0, "basis": "no history; estimates trusted as given"}
    est = sum(e for e, _ in pairs); act = sum(a for _, a in pairs)
    factor = round(min(3.0, max(0.5, (act + 2.0) / (est + 2.0))), 3)
    return {"factor": factor, "samples": len(pairs),
            "basis": f"{len(pairs)} finished tasks: estimated {est:.1f}h, actually took {act:.1f}h"}

def recommend(scored: list[dict]) -> dict | None:
    """Next-action coach: the single task to start now, with the reason."""
    open_tasks = [r for r in scored if r["remaining_hours"] > 0]
    if not open_tasks:
        return None
    top = open_tasks[0]
    return {"task": top["name"], "risk": top["risk"],
            "why": f"highest slip risk ({top['risk']}): {top['why']}",
            "first_block_hours": min(top["remaining_hours"], 1.0)}

SAMPLE = [
    {"name": "SLAY HACKS submission", "due": "2026-12-26", "effort_hours": 8, "done": 0.25},
    {"name": "ForgeHacks submission", "due": "2026-12-28", "effort_hours": 6, "done": 0.5},
    {"name": "Course assignment", "due": "2026-12-24", "effort_hours": 10, "done": 0},
]

def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Score deadline slip-risk and plan the sprint (offline).")
    p.add_argument("file", nargs="?", help="JSON list of {name,due,effort_hours,done}; --sample for demo")
    p.add_argument("--sample", action="store_true"); p.add_argument("--json", action="store_true")
    p.add_argument("--hours-per-day", type=float, default=3.0)
    p.add_argument("--today", default=None, help="YYYY-MM-DD (default: today)")
    p.add_argument("--history", default=None, help="JSON list of {estimated_hours, actual_hours} to calibrate estimates")
    a = p.parse_args(argv)
    raw = SAMPLE if a.sample else json.loads(open(a.file).read() if a.file else sys.stdin.read())
    tasks = [Task(t["name"], date.fromisoformat(t["due"]), float(t["effort_hours"]),
                  float(t.get("done", 0))) for t in raw]
    today = date.fromisoformat(a.today) if a.today else date.today()
    cal = calibrate(json.loads(open(a.history).read())) if a.history else calibrate([])
    out = plan(tasks, today, a.hours_per_day, cal["factor"])
    out["calibration_detail"] = cal
    if a.json:
        print(json.dumps(out, indent=2)); return 0
    for r in out["tasks_by_risk"]:
        print(f"[{r['risk'].upper():8}] {r['name']} — due {r['due']} ({r['days_left']}d), "
              f"{r['remaining_hours']}h left: {r['why']}")
    print(f"\nEstimate calibration x{cal['factor']} ({cal['basis']})")
    if out["next_action"]:
        na = out["next_action"]; print(f"Start now: {na['task']} — {na['why']}")
    print("\nDay plan:")
    for d in out["day_plan"]:
        print(" ", d["date"], ", ".join(f"{i['task']} {i['hours']}h" for i in d["items"]))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
