import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any

from backend.config import OBSIDIAN_LOG_DIR
from backend.tools.calendar_tool import CalendarTool
from backend.tools.todo_tool import TodoTool
from backend.tools.aw_tool import summarize_aw_for_date
from backend.tools.dashboard_tool import get_today_summary
from backend.utils.storage import save_last_review


def _seconds_to_hm(seconds: int) -> str:
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    return f"{hours}h {minutes}m"


def _format_events(events: List[Dict[str, Any]]) -> str:
    if not events:
        return "- None\n"
    lines = []
    for e in events:
        start = e.get("start", "")
        end = e.get("end", "")
        title = e.get("title", "")
        cal = e.get("calendar", "")
        lines.append(f"- {start} - {end} | {title} ({cal})")
    return "\n".join(lines) + "\n"


def _format_completed(tasks: List[Dict[str, Any]]) -> str:
    if not tasks:
        return "- None\n"
    lines = []
    for t in tasks:
        title = t.get("title", "")
        lst = t.get("list", "")
        lines.append(f"- {title} ({lst})")
    return "\n".join(lines) + "\n"


def generate_daily_review(
    target_date: datetime.date,
    log_dir: Optional[Path] = None,
) -> Path:
    log_dir = log_dir or OBSIDIAN_LOG_DIR
    log_dir.mkdir(parents=True, exist_ok=True)

    cal_tool = CalendarTool()
    todo_tool = TodoTool()

    events = cal_tool.list_events_for_date(target_date)
    completed_tasks = todo_tool.list_completed_tasks_for_date(target_date)

    aw_summary = summarize_aw_for_date(target_date)

    date_str = target_date.strftime("%Y-%m-%d")
    title = f"# Daily Review {date_str}\n\n"

    calendar_section = "## Calendar Events\n" + _format_events(events) + "\n"
    todo_section = "## Completed Reminders\n" + _format_completed(completed_tasks) + "\n"

    dashboard_section = ""
    if target_date == datetime.date.today():
        dashboard = get_today_summary()
        coffee_distance = dashboard.get("coffee_distance", "")
        completed_count = dashboard.get("completed_count")
        dash_events = dashboard.get("events", [])
        dashboard_section = (
            "## Dashboard Snapshot\n"
            f"- Coffee distance: {coffee_distance or '-'}\n"
            f"- Completed count: {completed_count if completed_count is not None else '-'}\n"
            "### Events (Dashboard)\n"
            f"{_format_events(dash_events)}\n"
        )

    if aw_summary.get("ok"):
        top_apps = aw_summary.get("top_apps", [])
        top_apps_lines = "\n".join([f"- {app}: {_seconds_to_hm(int(sec))}" for app, sec in top_apps]) or "- None"
        aw_section = (
            "## ActivityWatch Summary\n"
            f"- Total time: {_seconds_to_hm(aw_summary['total_seconds'])}\n"
            f"- Deep work: {_seconds_to_hm(aw_summary['deep_work_seconds'])}\n"
            f"- Meetings: {_seconds_to_hm(aw_summary['meeting_seconds'])}\n"
            f"- Entertainment: {_seconds_to_hm(aw_summary['entertainment_seconds'])}\n"
            f"### Top Apps\n{top_apps_lines}\n\n"
        )
    else:
        error = aw_summary.get("error", "ActivityWatch not reachable")
        aw_section = f"## ActivityWatch Summary\n- No data ({error})\n\n"

    content = title + calendar_section + todo_section + dashboard_section + aw_section

    out_path = log_dir / f"{date_str}.md"
    out_path.write_text(content, encoding="utf-8")
    save_last_review(str(out_path), date_str)
    return out_path
