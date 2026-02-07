import re
import subprocess
from typing import Dict, Any, List

from backend.tools.todo_tool import TodoTool


_ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def _strip_ansi(text: str) -> str:
    return _ANSI_RE.sub("", text)


def _parse_icalbuddy_events(output: str) -> List[Dict[str, Any]]:
    events: List[Dict[str, Any]] = []
    current_title = None
    current_calendar = None

    clean_output = _strip_ansi(output)

    for raw in clean_output.splitlines():
        line = raw.strip()
        if not line:
            continue

        # Example:
        # • Title (Calendar)
        #   21:00 - 22:00
        if line.startswith("•"):
            content = line.lstrip("•").strip()
            title = content
            calendar = "Unknown"
            if "(" in content and content.endswith(")"):
                parts = content.rsplit("(", 1)
                title = parts[0].strip()
                calendar = parts[1][:-1]
            current_title = title
            current_calendar = calendar
            events.append({
                "title": title,
                "calendar": calendar,
                "start": "",
                "end": "",
            })
            continue

        if " - " in line and current_title and events:
            start, end = [p.strip() for p in line.split(" - ", 1)]
            events[-1]["start"] = start
            events[-1]["end"] = end

    return events


def get_today_events() -> List[Dict[str, Any]]:
    try:
        # Use a lightweight icalBuddy call for today's events.
        result = subprocess.run(
            ["icalBuddy", "-f", "-n", "eventsToday"],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode not in (0, 1):
            if result.stderr.strip():
                print(f"icalBuddy error: {result.stderr.strip()}")
            raise RuntimeError(f"icalBuddy exit status {result.returncode}")
        raw = result.stdout
        events = _parse_icalbuddy_events(raw)
        print(f"[dashboard] icalBuddy raw: {raw!r}")
        print(f"[dashboard] today events: {events}")
        return events
    except Exception as e:
        print(f"Error listing calendar events: {e}")
        return []

def get_coffee_distance(shortcut_name: str = "JM · Location") -> str:
    """通过快捷指令获取当前距咖啡馆的距离（返回原始字符串）"""
    safe_name = shortcut_name.replace('"', '\\"')
    script = f'''
    tell application "Shortcuts Events"
        run the shortcut named "{safe_name}"
    end tell
    '''
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        if "User canceled" in e.stderr or "error -128" in e.stderr:
            return "已取消"
        print(f"Error running shortcut {shortcut_name}: {e.stderr.strip()}")
        return "获取失败"
    except Exception as e:
        print(f"Error running shortcut {shortcut_name}: {e}")
        return "获取失败"

def get_today_summary() -> Dict[str, Any]:
    # Prefer shortcut-based completed list for speed.
    todo_tool = TodoTool()
    completed = todo_tool.list_completed_from_shortcut("JM · Done Today")
    return {
        "events": get_today_events(),
        "completed": completed,
        "completed_count": len(completed),
        "coffee_distance": get_coffee_distance(),
    }
