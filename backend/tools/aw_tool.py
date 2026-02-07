import datetime
import socket
from typing import Dict, Any, List, Tuple, Optional

from aw_client import ActivityWatchClient
from aw_client.classes import default_classes
from aw_client.queries import DesktopQueryParams, canonicalEvents


def _build_query(hostname: str) -> str:
    canonical_query = canonicalEvents(
        DesktopQueryParams(
            bid_window=f"aw-watcher-window_{hostname}",
            bid_afk=f"aw-watcher-afk_{hostname}",
            classes=default_classes,
        )
    )
    return f"""
    {canonical_query}
    RETURN = {{"events": events}};
    """


def _local_day_range_utc(target_date: datetime.date) -> Tuple[datetime.datetime, datetime.datetime]:
    local_tz = datetime.datetime.now().astimezone().tzinfo
    start_local = datetime.datetime.combine(target_date, datetime.time.min, tzinfo=local_tz)
    end_local = datetime.datetime.combine(target_date, datetime.time.max, tzinfo=local_tz)
    return start_local.astimezone(datetime.timezone.utc), end_local.astimezone(datetime.timezone.utc)


def summarize_aw_for_date(target_date: datetime.date) -> Dict[str, Any]:
    try:
        hostname = socket.gethostname()
        client = ActivityWatchClient("backend")
        query = _build_query(hostname)
        start_utc, end_utc = _local_day_range_utc(target_date)
        data = client.query(query, [(start_utc, end_utc)])
        events = data[0].get("events", []) if data else []
    except (SystemExit, Exception) as e:
        return {
            "ok": False,
            "error": str(e),
            "total_seconds": 0,
            "deep_work_seconds": 0,
            "entertainment_seconds": 0,
            "meeting_seconds": 0,
            "top_apps": [],
        }

    total = 0.0
    deep = 0.0
    entertainment = 0.0
    meeting = 0.0
    app_totals: Dict[str, float] = {}

    deep_apps = {"code", "cursor", "pycharm", "vscode", "terminal", "iterm", "iterm2"}
    entertainment_apps = {"youtube", "bilibili", "netflix", "iqiyi"}
    meeting_keywords = {"meeting", "zoom", "teams", "会议"}

    for evt in events:
        duration = float(evt.get("duration", 0))
        data = evt.get("data", {}) if isinstance(evt, dict) else {}
        app = (data.get("app") or data.get("application") or "").lower()
        title = (data.get("title") or "").lower()

        total += duration
        if app:
            app_totals[app] = app_totals.get(app, 0) + duration

        if app in deep_apps:
            deep += duration
        if any(k in title for k in meeting_keywords):
            meeting += duration
        if app in entertainment_apps:
            entertainment += duration

    top_apps = sorted(app_totals.items(), key=lambda x: x[1], reverse=True)[:5]

    return {
        "ok": True,
        "total_seconds": int(total),
        "deep_work_seconds": int(deep),
        "entertainment_seconds": int(entertainment),
        "meeting_seconds": int(meeting),
        "top_apps": top_apps,
    }


def longest_not_afk_for_date(target_date: datetime.date) -> Dict[str, Any]:
    try:
        hostname = socket.gethostname()
        client = ActivityWatchClient("backend")
        bucket_id = f"aw-watcher-afk_{hostname}"
        buckets = client.get_buckets()
        if bucket_id not in buckets:
            return {
                "ok": False,
                "error": f"AFK bucket not found: {bucket_id}",
                "seconds": 0,
                "start": None,
                "end": None,
            }

        start_utc, end_utc = _local_day_range_utc(target_date)
        events = client.get_events(bucket_id, start=start_utc, end=end_utc)
    except (SystemExit, Exception) as e:
        return {
            "ok": False,
            "error": str(e),
            "seconds": 0,
            "start": None,
            "end": None,
        }

    local_tz = datetime.datetime.now().astimezone().tzinfo
    max_seconds = 0.0
    max_start: Optional[datetime.datetime] = None
    max_end: Optional[datetime.datetime] = None

    for evt in events:
        data = evt.data or {}
        status = str(data.get("status", "")).lower()
        if status != "not-afk":
            continue

        evt_start = evt.timestamp
        evt_end = evt.timestamp + evt.duration
        clip_start = max(evt_start, start_utc)
        clip_end = min(evt_end, end_utc)
        duration = (clip_end - clip_start).total_seconds()
        if duration <= 0:
            continue

        if duration > max_seconds:
            max_seconds = duration
            max_start = clip_start
            max_end = clip_end

    return {
        "ok": True,
        "seconds": int(max_seconds),
        "start": max_start.astimezone(local_tz).isoformat() if max_start else None,
        "end": max_end.astimezone(local_tz).isoformat() if max_end else None,
    }
