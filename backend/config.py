import os
from pathlib import Path
from typing import Any, Dict

try:
    import yaml  # type: ignore
except Exception:  # pragma: no cover
    yaml = None

# Project root: .../SparkieCalendar
BASE_DIR = Path(__file__).resolve().parent.parent


def _load_yaml_config() -> Dict[str, Any]:
    """Load first available YAML config file from project root."""
    candidates = [
        BASE_DIR / "config.local.yaml",
        BASE_DIR / "config.yaml",
    ]
    for path in candidates:
        if not path.exists():
            continue
        if yaml is None:
            print("[config] PyYAML not installed; skip YAML config loading.")
            return {}
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            if isinstance(data, dict):
                return data
        except Exception as e:
            print(f"[config] Failed to load {path}: {e}")
    return {}


def _get(cfg: Dict[str, Any], *keys: str, default: Any = None) -> Any:
    cur: Any = cfg
    for key in keys:
        if not isinstance(cur, dict):
            return default
        cur = cur.get(key)
    return cur if cur is not None else default


_CFG = _load_yaml_config()

# Data paths
DATA_DIR = BASE_DIR / "data"
LOG_DIR = DATA_DIR / "logs"
LAST_PLAN_FILE = DATA_DIR / "last_plan.json"
LAST_REVIEW_FILE = DATA_DIR / "last_review.json"

DATA_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

# LLM API config (environment variables override YAML)
VAPI_BASE_URL = os.getenv("OPENAI_BASE_URL") or _get(_CFG, "api", "base_url", default="https://api.openai.com/v1")
VAPI_API_KEY = os.getenv("OPENAI_API_KEY") or _get(_CFG, "api", "api_key", default="")
VAPI_MODEL = os.getenv("OPENAI_MODEL") or _get(_CFG, "api", "model", default="gpt-4o")

# Calendar config
DEFAULT_CALENDAR = os.getenv("DEFAULT_CALENDAR") or _get(_CFG, "calendar", "default_calendar", default="Calendar")

# Obsidian config
OBSIDIAN_LOG_DIR = Path(
    os.getenv("OBSIDIAN_LOG_DIR")
    or _get(_CFG, "obsidian", "log_dir", default=str(BASE_DIR / "data" / "obsidian_logs"))
)

# Task preferences
USER_PREFS_FILE = BASE_DIR / "DevelopDoc" / "USER_PREFERENCES.md"
WORKDAY_START = os.getenv("WORKDAY_START") or _get(_CFG, "workday", "start", default="10:00")
WORKDAY_END = os.getenv("WORKDAY_END") or _get(_CFG, "workday", "end", default="23:30")
DEFAULT_TASK_MINUTES = int(
    os.getenv("DEFAULT_TASK_MINUTES")
    or _get(_CFG, "workday", "default_task_minutes", default=90)
)
