import re
import datetime
from typing import List, Dict, Any, Optional, Tuple
from backend.utils.llm import parse_actions_with_llm, parse_event_with_llm, breakdown_tasks_with_llm
from backend.tools.calendar_tool import CalendarTool
from backend.tools.todo_tool import TodoTool
from backend.utils.storage import save_plan
from backend.config import WORKDAY_START, WORKDAY_END, DEFAULT_TASK_MINUTES

def simple_regex_parse(text: str) -> Dict[str, Any]:
    """
    尝试简单的正则解析。
    格式支持: YYYY-MM-DD HH:MM-HH:MM Title #Calendar
    例如: 2023-10-27 14:00-15:00 Test Event #Work
    """
    pattern = r"(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})-(\d{2}:\d{2})\s+(.+?)(?:\s+#(\w+))?$"
    match = re.match(pattern, text.strip())
    
    if match:
        date_part, start_time, end_time, title, cal_name = match.groups()
        return {
            "title": title,
            "start_time": f"{date_part} {start_time}",
            "end_time": f"{date_part} {end_time}",
            "calendar_name": cal_name if cal_name else None,
            "notes": "Parsed via Regex"
        }
    return None

def _normalize_date_time(value: Optional[str], default_time: str) -> Optional[str]:
    if not value:
        return None
    raw = value.strip()
    try:
        datetime.datetime.strptime(raw, "%Y-%m-%d %H:%M")
        return raw
    except Exception:
        pass
    try:
        datetime.datetime.strptime(raw, "%Y-%m-%d")
        return f"{raw} {default_time}"
    except Exception:
        return value

def _normalize_actions(actions: List[Dict[str, Any]]) -> None:
    for action in actions:
        action_type = action.get("type")
        payload = action.get("payload", {})
        if action_type == "add_calendar_event":
            start = _normalize_date_time(payload.get("start"), "09:00")
            end = _normalize_date_time(payload.get("end"), "10:00")
            if start and not end:
                try:
                    start_dt = datetime.datetime.strptime(start, "%Y-%m-%d %H:%M")
                    end = (start_dt + datetime.timedelta(hours=1)).strftime("%Y-%m-%d %H:%M")
                except Exception:
                    pass
            payload["start"] = start
            if end:
                payload["end"] = end
        elif action_type == "edit_calendar_event":
            payload["old_start"] = _normalize_date_time(payload.get("old_start"), "09:00")
            if payload.get("new_start"):
                payload["new_start"] = _normalize_date_time(payload.get("new_start"), "09:00")
            if payload.get("new_end"):
                payload["new_end"] = _normalize_date_time(payload.get("new_end"), "10:00")
        elif action_type == "delete_calendar_event":
            payload["start"] = _normalize_date_time(payload.get("start"), "09:00")
        elif action_type in {"add_todo", "edit_todo"}:
            if payload.get("due"):
                payload["due"] = _normalize_date_time(payload.get("due"), "18:00")
            if payload.get("new_due"):
                payload["new_due"] = _normalize_date_time(payload.get("new_due"), "18:00")

def _best_match(name: Optional[str], options: List[str]) -> Optional[str]:
    if not options:
        return None
    if not name:
        return options[0]
    if name in options:
        return name
    lower = name.lower()
    for opt in options:
        if opt.lower() == lower:
            return opt
    for opt in options:
        if lower in opt.lower():
            return opt
    return options[0]

def _parse_daily_repeat_count(text: str) -> Optional[int]:
    normalized = text.lower().strip()
    has_daily = any(token in normalized for token in ["每天", "每一天", "daily", "every day"])
    if not has_daily:
        return None

    match_days = re.search(r"(?:接下来|未来|接下来的|最近)?\s*(\d+)\s*天", normalized)
    if match_days:
        try:
            return int(match_days.group(1))
        except Exception:
            return None

    if re.search(r"(接下来|未来|下|下一)?\s*(一周|1周|7天)", normalized):
        return 7

    return None


def _expand_daily_actions(actions: List[Dict[str, Any]], count: int) -> List[Dict[str, Any]]:
    if count <= 1:
        return actions

    action = actions[0]
    payload = action.get("payload", {})
    fmt = "%Y-%m-%d %H:%M"
    try:
        start_dt = datetime.datetime.strptime(payload["start"], fmt)
        end_dt = datetime.datetime.strptime(payload["end"], fmt)
    except Exception:
        return actions

    expanded: List[Dict[str, Any]] = []
    for offset in range(count):
        new_action = {
            "type": action.get("type"),
            "payload": {**payload},
        }
        delta = datetime.timedelta(days=offset)
        new_action["payload"]["start"] = (start_dt + delta).strftime(fmt)
        new_action["payload"]["end"] = (end_dt + delta).strftime(fmt)
        expanded.append(new_action)
    return expanded


def _expand_recurrence_from_text(text: str, actions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if len(actions) != 1:
        return actions
    action = actions[0]
    if action.get("type") != "add_calendar_event":
        return actions

    count = _parse_daily_repeat_count(text)
    if not count:
        return actions

    return _expand_daily_actions(actions, count)


def create_plan(text: str) -> List[Dict[str, Any]]:
    """
    生成执行计划 (Actions)
    """
    cal_tool = CalendarTool()
    available_calendars = cal_tool.get_calendars()
    todo_tool = TodoTool()
    available_lists = todo_tool.get_lists()

    print("Using LLM to parse...")
    parsed = parse_actions_with_llm(text, available_calendars, available_lists)

    if "error" in parsed:
        raise ValueError(f"Could not parse request: {parsed['error']}")

    actions = parsed.get("actions") if isinstance(parsed, dict) else parsed
    if not isinstance(actions, list) or not actions:
        raise ValueError("LLM returned empty actions.")

    _normalize_actions(actions)

    # 4. 校验并补全 calendar/list
    for action in actions:
        action_type = action.get("type")
        payload = action.get("payload", {})

        if action_type in {"add_calendar_event", "edit_calendar_event", "delete_calendar_event"}:
            cal_name = payload.get("calendar")
            target_cal = _best_match(cal_name, available_calendars)
            if not target_cal:
                raise ValueError("No available calendars found.")
            payload["calendar"] = target_cal

        if action_type in {"add_todo", "edit_todo", "complete_todo", "delete_todo"}:
            list_name = payload.get("list")
            target_list = _best_match(list_name, available_lists)
            if not target_list:
                raise ValueError("No available todo lists found.")
            payload["list"] = target_list

    actions = _expand_recurrence_from_text(text, actions)

    save_plan(actions)
    return actions


def create_event_plan(text: str) -> List[Dict[str, Any]]:
    """
    生成单个日历事件的执行计划 (Actions)
    """
    cal_tool = CalendarTool()
    available_calendars = cal_tool.get_calendars()

    event_data = parse_event_with_llm(text, available_calendars)
    if "error" in event_data:
        raise ValueError(f"Could not parse event: {event_data['error']}")

    action = {
        "type": "add_calendar_event",
        "payload": {
            "title": event_data["title"],
            "start": event_data["start_time"],
            "end": event_data["end_time"],
            "calendar": _best_match(event_data.get("calendar_name"), available_calendars),
            "notes": event_data.get("notes", "")
        }
    }
    if not action["payload"]["calendar"]:
        raise ValueError("No available calendars found.")
    actions = [action]
    save_plan(actions)
    return actions


def create_todo_plan(text: str) -> List[Dict[str, Any]]:
    """
    生成待办相关的执行计划 (Actions)
    """
    cal_tool = CalendarTool()
    available_calendars = cal_tool.get_calendars()
    todo_tool = TodoTool()
    available_lists = todo_tool.get_lists()

    parsed = parse_actions_with_llm(text, available_calendars, available_lists)
    if "error" in parsed:
        raise ValueError(f"Could not parse request: {parsed['error']}")

    actions = parsed.get("actions") if isinstance(parsed, dict) else parsed
    if not isinstance(actions, list) or not actions:
        raise ValueError("LLM returned empty actions.")

    todo_types = {"add_todo", "edit_todo", "complete_todo", "delete_todo"}
    for action in actions:
        action_type = action.get("type")
        if action_type not in todo_types:
            raise ValueError(f"Non-todo action returned: {action_type}")
        payload = action.get("payload", {})
        target_list = _best_match(payload.get("list"), available_lists)
        if not target_list:
            raise ValueError("No available todo lists found.")
        payload["list"] = target_list

    save_plan(actions)
    return actions


def create_breakdown_plan(text: str) -> List[Dict[str, Any]]:
    """
    生成任务拆解的执行计划 (Actions)
    """
    todo_tool = TodoTool()
    available_lists = todo_tool.get_lists()

    parsed = breakdown_tasks_with_llm(text, available_lists)
    if "error" in parsed:
        raise ValueError(f"Could not parse breakdown: {parsed['error']}")

    actions = parsed.get("actions")
    if not isinstance(actions, list) or not actions:
        raise ValueError("LLM returned empty actions.")

    def _extract_list_from_text(raw: str, options: List[str]) -> Tuple[Optional[str], Optional[str]]:
        if not raw:
            return None, None
        explicit = None
        pattern = r"(?:放到|加入|放在)\s*[\"“”']?([^\"“”'列表清单]+)"
        m = re.search(pattern, raw)
        if m:
            explicit = m.group(1).strip()
        matched = None
        if options:
            for opt in options:
                if opt in raw:
                    matched = opt
                    break
                if opt.strip('"“”') in raw:
                    matched = opt
                    break
        return explicit, matched

    explicit_list, forced_list = _extract_list_from_text(text, available_lists)
    if explicit_list and not forced_list:
        raise ValueError(f"List '{explicit_list}' not found. Available: {available_lists}")

    for action in actions:
        if action.get("type") != "add_todo":
            continue
        payload = action.get("payload", {})
        if forced_list:
            target_list = forced_list
        else:
            target_list = _best_match(payload.get("list"), available_lists)
        if not target_list:
            raise ValueError("No available todo lists found.")
        payload["list"] = target_list

    _assign_due_dates_with_schedule(actions)
    _normalize_actions(actions)

    save_plan(actions)
    return actions


def _parse_time_str(t: str) -> datetime.time:
    return datetime.datetime.strptime(t, "%H:%M").time()


def _event_to_interval(event: Dict[str, Any]) -> Optional[Tuple[datetime.datetime, datetime.datetime]]:
    start = event.get("start")
    end = event.get("end")
    if not start or not end:
        return None
    fmt = "%Y-%m-%d %H:%M"
    try:
        start_dt = datetime.datetime.strptime(start, fmt)
        end_dt = datetime.datetime.strptime(end, fmt)
    except Exception:
        return None
    if end_dt <= start_dt:
        return None
    return start_dt, end_dt


def _subtract_intervals(base: List[Tuple[datetime.datetime, datetime.datetime]],
                        blocks: List[Tuple[datetime.datetime, datetime.datetime]]) -> List[Tuple[datetime.datetime, datetime.datetime]]:
    available = base[:]
    for b_start, b_end in blocks:
        new_available = []
        for a_start, a_end in available:
            if b_end <= a_start or b_start >= a_end:
                new_available.append((a_start, a_end))
                continue
            if b_start > a_start:
                new_available.append((a_start, b_start))
            if b_end < a_end:
                new_available.append((b_end, a_end))
        available = new_available
    return available


def _build_free_slots(start_date: datetime.date,
                      end_date: datetime.date,
                      deadline_dt: datetime.datetime) -> List[Tuple[datetime.datetime, datetime.datetime]]:
    cal_tool = CalendarTool()
    slots: List[Tuple[datetime.datetime, datetime.datetime]] = []
    day = start_date
    work_start = _parse_time_str(WORKDAY_START)
    work_end = _parse_time_str(WORKDAY_END)

    while day <= end_date:
        day_start = datetime.datetime.combine(day, work_start)
        day_end = datetime.datetime.combine(day, work_end)
        if day == deadline_dt.date() and deadline_dt.time() < work_end:
            day_end = datetime.datetime.combine(day, deadline_dt.time())

        events = cal_tool.list_events_for_date(day)
        blocks = []
        for e in events:
            interval = _event_to_interval(e)
            if interval:
                blocks.append(interval)

        free = _subtract_intervals([(day_start, day_end)], blocks)
        slots.extend(free)
        day += datetime.timedelta(days=1)

    return slots


def _assign_due_dates_with_schedule(actions: List[Dict[str, Any]]) -> None:
    now = datetime.datetime.now()
    today = now.date()

    # find overall deadline from actions (max due)
    fmt = "%Y-%m-%d %H:%M"
    due_list = []
    for action in actions:
        payload = action.get("payload", {})
        due_str = payload.get("due")
        if due_str:
            try:
                due_list.append(datetime.datetime.strptime(due_str, fmt))
            except Exception:
                continue

    if due_list:
        overall_deadline = max(due_list)
    else:
        overall_deadline = now + datetime.timedelta(days=7)

    start_date = today if now.time() <= _parse_time_str(WORKDAY_END) else today + datetime.timedelta(days=1)
    end_date = overall_deadline.date()
    if end_date < start_date:
        end_date = start_date

    slots = _build_free_slots(start_date, end_date, overall_deadline)

    default_duration = datetime.timedelta(minutes=DEFAULT_TASK_MINUTES)
    assigned_count = 0
    fallback_increment = datetime.timedelta(minutes=10)

    for action in actions:
        if action.get("type") != "add_todo":
            continue
        if action.get("fixed_due") and action.get("payload", {}).get("due"):
            continue

        payload = action.get("payload", {})
        if not slots:
            # fallback: distribute on deadline day with slight increments
            base_due = datetime.datetime.combine(end_date, _parse_time_str(WORKDAY_END))
            if end_date == overall_deadline.date() and overall_deadline < base_due:
                base_due = overall_deadline
            due_dt = base_due + (assigned_count * fallback_increment)
            if due_dt > overall_deadline:
                due_dt = overall_deadline
            payload["due"] = due_dt.strftime(fmt)
            assigned_count += 1
            continue

        # find first slot that fits
        slot_index = None
        for i, (s_start, s_end) in enumerate(slots):
            if s_end - s_start >= default_duration:
                slot_index = i
                break
        if slot_index is None:
            base_due = datetime.datetime.combine(end_date, _parse_time_str(WORKDAY_END))
            if end_date == overall_deadline.date() and overall_deadline < base_due:
                base_due = overall_deadline
            due_dt = base_due + (assigned_count * fallback_increment)
            if due_dt > overall_deadline:
                due_dt = overall_deadline
            payload["due"] = due_dt.strftime(fmt)
            assigned_count += 1
            continue

        s_start, s_end = slots.pop(slot_index)
        due_dt = s_start + default_duration
        if due_dt > overall_deadline:
            due_dt = overall_deadline
        payload["due"] = due_dt.strftime(fmt)

        # push remaining time in slot back if any
        if s_end - due_dt >= datetime.timedelta(minutes=15):
            slots.insert(slot_index, (due_dt, s_end))
