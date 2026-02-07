import datetime
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.config import OBSIDIAN_LOG_DIR
from backend.orchestrator.review import generate_daily_review
from backend.cli import capture_plan, breakdown_plan, commit_plan
from backend.utils.storage import load_last_review
from backend.tools.aw_tool import summarize_aw_for_date, longest_not_afk_for_date
from backend.tools.calendar_tool import CalendarTool
from backend.tools.dashboard_tool import get_today_summary
from backend.tools.todo_tool import TodoTool

app = FastAPI(title="JM Agent API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:1420",
        "http://127.0.0.1:1420",
        "http://localhost:1107",
        "http://127.0.0.1:1107",
        "tauri://localhost",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ReviewRequest(BaseModel):
    date: Optional[str] = None  # YYYY-MM-DD


class AssistantRequest(BaseModel):
    text: str
    execute: bool = False
    mode: Optional[str] = None


@app.post("/assistant/commit")
def assistant_commit():
    try:
        return commit_plan()
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _parse_date(date_str: Optional[str]) -> datetime.date:
    if not date_str:
        return datetime.date.today()
    return datetime.date.fromisoformat(date_str)


@app.get("/health")
def health():
    return {"ok": True}

@app.get("/dashboard/today")
def dashboard_today():
    try:
        data = get_today_summary()
        return {"ok": True, **data}
    except Exception as e:
        return {"ok": False, "error": str(e), "events": [], "completed": []}


@app.get("/activity/today")
def activity_today():
    target_date = datetime.date.today()
    summary = summarize_aw_for_date(target_date)
    longest = longest_not_afk_for_date(target_date)
    if not summary.get("ok"):
        return summary
    if not longest.get("ok"):
        return {**summary, "longest_not_afk_error": longest.get("error")}
    return {**summary, **{
        "longest_not_afk_seconds": longest.get("seconds", 0),
        "longest_not_afk_start": longest.get("start"),
        "longest_not_afk_end": longest.get("end"),
    }}


@app.get("/activity/date")
def activity_date(date: str):
    try:
        target_date = _parse_date(date)
        summary = summarize_aw_for_date(target_date)
        longest = longest_not_afk_for_date(target_date)
        if not summary.get("ok"):
            return summary
        if not longest.get("ok"):
            return {**summary, "longest_not_afk_error": longest.get("error")}
        return {**summary, **{
            "longest_not_afk_seconds": longest.get("seconds", 0),
            "longest_not_afk_start": longest.get("start"),
            "longest_not_afk_end": longest.get("end"),
        }}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.get("/calendar/today")
def calendar_today():
    try:
        cal_tool = CalendarTool()
        return {"ok": True, "events": cal_tool.list_events_for_date(datetime.date.today())}
    except Exception as e:
        return {"ok": False, "error": str(e), "events": []}


@app.get("/calendar/date")
def calendar_date(date: str):
    try:
        target_date = _parse_date(date)
        cal_tool = CalendarTool()
        return {"ok": True, "events": cal_tool.list_events_for_date(target_date)}
    except Exception as e:
        return {"ok": False, "error": str(e), "events": []}


@app.get("/todo/completed")
def todo_completed(date: str):
    try:
        target_date = _parse_date(date)
        todo_tool = TodoTool()
        return {"ok": True, "tasks": todo_tool.list_completed_tasks_for_date(target_date)}
    except Exception as e:
        return {"ok": False, "error": str(e), "tasks": []}


@app.get("/todo/completed/recent")
def todo_completed_recent(limit: int = 5, lookback_days: int = 30):
    try:
        todo_tool = TodoTool()
        tasks = todo_tool.list_recent_completed_tasks(limit=limit, lookback_days=lookback_days)
        return {"ok": True, "tasks": tasks}
    except Exception as e:
        return {"ok": False, "error": str(e), "tasks": []}


@app.post("/review/generate")
def review_generate(payload: ReviewRequest):
    try:
        target_date = _parse_date(payload.date)
        out_path = generate_daily_review(target_date=target_date, log_dir=OBSIDIAN_LOG_DIR)
        return {"ok": True, "path": str(out_path)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.get("/review/last")
def review_last():
    try:
        data = load_last_review()
        if not data:
            return {"ok": True, "last": None}
        return {"ok": True, "last": data}
    except Exception as e:
        return {"ok": False, "error": str(e), "last": None}


@app.post("/assistant/command")
def assistant_command(payload: AssistantRequest):
    try:
        mode = (payload.mode or "auto").lower()
        if mode == "event":
            actions = capture_plan(payload.text)
        elif mode == "todo":
            actions = capture_plan(payload.text)
        elif mode == "breakdown":
            actions = breakdown_plan(payload.text)
        else:
            actions = capture_plan(payload.text)
        result = {"ok": True, "actions": actions}
        if payload.execute:
            exec_result = commit_plan()
            result["execute"] = exec_result if isinstance(exec_result, dict) else {"ok": False, "error": "Commit failed"}
        return result
    except Exception as e:
        return {"ok": False, "error": str(e)}
