import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from backend.config import LAST_PLAN_FILE, LAST_REVIEW_FILE, LOG_DIR

def save_plan(plan: List[Dict[str, Any]]) -> None:
    """保存当前的执行计划到文件"""
    data = {
        "timestamp": time.time(),
        "created_at": datetime.now().isoformat(),
        "actions": plan
    }
    with open(LAST_PLAN_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def load_plan() -> Optional[List[Dict[str, Any]]]:
    """读取最近的执行计划"""
    if not LAST_PLAN_FILE.exists():
        return None
    try:
        with open(LAST_PLAN_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("actions")
    except Exception:
        return None

def clear_plan() -> None:
    """清除执行计划（执行后调用）"""
    if LAST_PLAN_FILE.exists():
        LAST_PLAN_FILE.unlink()

def log_execution(action: str, result: Any, status: str = "success") -> None:
    """记录执行日志"""
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "action": action,
        "status": status,
        "result": result
    }
    
    # 按日期分割日志文件
    date_str = datetime.now().strftime("%Y-%m-%d")
    log_file = LOG_DIR / f"execution_{date_str}.jsonl"
    
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")


def save_last_review(path: str, date: str) -> None:
    data = {
        "timestamp": time.time(),
        "created_at": datetime.now().isoformat(),
        "date": date,
        "path": path,
    }
    with open(LAST_REVIEW_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_last_review() -> Optional[Dict[str, Any]]:
    if not LAST_REVIEW_FILE.exists():
        return None
    try:
        with open(LAST_REVIEW_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None
