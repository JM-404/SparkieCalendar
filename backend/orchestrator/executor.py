import datetime
from typing import List, Dict, Any
from backend.tools.calendar_tool import CalendarTool
from backend.tools.todo_tool import TodoTool
from backend.utils.storage import log_execution

def execute_plan(plan: List[Dict[str, Any]]):
    """
    执行计划中的所有 Action
    """
    cal_tool = CalendarTool()
    todo_tool = TodoTool()
    results = []

    for action in plan:
        action_type = action.get("type")
        payload = action.get("payload", {})
        try:
            fmt = "%Y-%m-%d %H:%M"

            if action_type == "add_calendar_event":
                start_dt = datetime.datetime.strptime(payload["start"], fmt)
                end_dt = datetime.datetime.strptime(payload["end"], fmt)
                res = cal_tool.add_event(
                    title=payload["title"],
                    start_dt=start_dt,
                    end_dt=end_dt,
                    calendar_name=payload["calendar"],
                    notes=payload.get("notes", "")
                )
                log_execution(action_type, res, "success")
                results.append(res)
                print(f"✅ Event created: {res['title']} at {res['start']}")

            elif action_type == "edit_calendar_event":
                old_start_dt = datetime.datetime.strptime(payload["old_start"], fmt)
                new_start_dt = (
                    datetime.datetime.strptime(payload["new_start"], fmt)
                    if payload.get("new_start") else None
                )
                new_end_dt = (
                    datetime.datetime.strptime(payload["new_end"], fmt)
                    if payload.get("new_end") else None
                )
                res = cal_tool.update_event(
                    calendar_name=payload["calendar"],
                    old_title=payload["old_title"],
                    old_start_dt=old_start_dt,
                    new_title=payload.get("new_title"),
                    new_start_dt=new_start_dt,
                    new_end_dt=new_end_dt,
                )
                log_execution(action_type, res, "success")
                results.append(res)
                print(f"✅ Event updated: {payload['old_title']}")

            elif action_type == "delete_calendar_event":
                start_dt = datetime.datetime.strptime(payload["start"], fmt)
                res = cal_tool.delete_event(
                    title=payload["title"],
                    start_dt=start_dt,
                    calendar_name=payload["calendar"],
                )
                log_execution(action_type, res, "success")
                results.append(res)
                print(f"✅ Event deleted: {payload['title']}")

            elif action_type == "add_todo":
                due_dt = (
                    datetime.datetime.strptime(payload["due"], fmt)
                    if payload.get("due") else None
                )
                res = todo_tool.add_task(
                    title=payload["title"],
                    list_name=payload["list"],
                    due_dt=due_dt,
                    notes=payload.get("notes", "")
                )
                log_execution(action_type, res, "success")
                results.append(res)
                print(f"✅ Todo added: {payload['title']}")

            elif action_type == "edit_todo":
                new_due_dt = (
                    datetime.datetime.strptime(payload["new_due"], fmt)
                    if payload.get("new_due") else None
                )
                res = todo_tool.update_task(
                    title=payload["title"],
                    list_name=payload["list"],
                    new_title=payload.get("new_title"),
                    new_list_name=payload.get("new_list"),
                    new_due_dt=new_due_dt,
                    new_notes=payload.get("new_notes"),
                    clear_due=bool(payload.get("clear_due")),
                )
                log_execution(action_type, res, "success")
                results.append(res)
                print(f"✅ Todo updated: {payload['title']}")

            elif action_type == "complete_todo":
                res = todo_tool.complete_task(
                    title=payload["title"],
                    list_name=payload["list"]
                )
                log_execution(action_type, res, "success")
                results.append(res)
                print(f"✅ Todo completed: {payload['title']}")

            elif action_type == "delete_todo":
                res = todo_tool.delete_task(
                    title=payload["title"],
                    list_name=payload["list"]
                )
                log_execution(action_type, res, "success")
                results.append(res)
                print(f"✅ Todo deleted: {payload['title']}")

            else:
                raise ValueError(f"Unknown action type: {action_type}")

        except Exception as e:
            log_execution(action_type or "unknown", str(e), "failed")
            print(f"❌ Failed to execute action {action_type}: {e}")
            raise e
    return results
