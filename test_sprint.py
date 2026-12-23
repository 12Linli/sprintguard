from datetime import date
from sprint import Task, plan

TODAY = date(2026, 12, 22)

def test_overdue_and_critical_rank_first():
    out = plan([Task("easy", date(2027, 1, 10), 2),
                Task("late", date(2026, 12, 20), 3),
                Task("huge", date(2026, 12, 24), 20)], TODAY)
    assert [t["name"] for t in out["tasks_by_risk"]] == ["late", "huge", "easy"]
    assert out["tasks_by_risk"][0]["risk"] == "overdue"
    assert out["tasks_by_risk"][1]["risk"] == "critical"

def test_done_task_is_done_and_unplanned():
    out = plan([Task("finished", date(2026, 12, 23), 5, done=1.0)], TODAY)
    assert out["tasks_by_risk"][0]["risk"] == "done"
    assert out["day_plan"] == []

def test_day_plan_respects_daily_budget():
    out = plan([Task("a", date(2026, 12, 30), 7)], TODAY, hours_per_day=3)
    assert [sum(i["hours"] for i in d["items"]) for d in out["day_plan"]] == [3, 3, 1]

def test_partial_progress_reduces_remaining():
    t = Task("half", date(2026, 12, 26), 8, done=0.5)
    assert t.remaining == 4.0
    assert t.risk(TODAY)["risk"] in ("low", "medium", "high")

from sprint import calibrate, recommend

def test_calibration_learns_underestimation():  # added 2026-12-23
    cal = calibrate([{"estimated_hours": 2, "actual_hours": 4},
                     {"estimated_hours": 3, "actual_hours": 6}])
    assert cal["samples"] == 2 and cal["factor"] > 1.5
    # calibrated effort can flip a task into a higher risk band
    t = Task("essay", date(2026, 12, 25), 4)
    assert t.risk(TODAY, 3.0, cal["factor"])["remaining_hours"] > t.risk(TODAY)["remaining_hours"]

def test_calibration_no_history_and_clipped():
    assert calibrate([])["factor"] == 1.0
    wild = calibrate([{"estimated_hours": 0.1, "actual_hours": 100}])
    assert wild["factor"] == 3.0  # outlier clipped, plan cannot explode

def test_recommend_picks_riskiest_open_task():
    out = plan([Task("easy", date(2027, 1, 10), 2),
                Task("huge", date(2026, 12, 24), 20)], TODAY)
    assert out["next_action"]["task"] == "huge"
    assert recommend(plan([Task("done", date(2026, 12, 23), 1, done=1.0)], TODAY)["tasks_by_risk"]) is None
