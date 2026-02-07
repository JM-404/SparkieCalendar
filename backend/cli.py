import typer
import json
import sys
import time
from pathlib import Path

# 将 src 目录加入 sys.path，确保可以直接运行脚本而不报错
sys.path.append(str(Path(__file__).resolve().parent.parent))

from rich import print as rprint
from rich.table import Table
from backend.tools.calendar_tool import CalendarTool
from backend.tools.todo_tool import TodoTool
from backend.orchestrator.planner import create_plan, create_breakdown_plan
from backend.orchestrator.executor import execute_plan
from backend.orchestrator.review import generate_daily_review
from backend.tools.aw_tool import longest_not_afk_for_date
from backend.utils.storage import load_plan, clear_plan
from backend.config import OBSIDIAN_LOG_DIR
import datetime

app = typer.Typer(help="JM Calendar & Todo Agent (MVP)")

def capture_plan(text: str):
    return create_plan(text)


def breakdown_plan(text: str):
    return create_breakdown_plan(text)


def commit_plan():
    plan = load_plan()
    if not plan:
        return {"ok": False, "error": "No pending plan found."}
    exec_result = execute_plan(plan)
    clear_plan()
    return {"ok": True, "results": exec_result}

@app.command()
def calendars():
    """列出所有可用日历"""
    tool = CalendarTool()
    cals = tool.get_calendars()
    rprint(f"[bold green]Available Calendars:[/bold green]")
    for c in cals:
        rprint(f"- {c}")

@app.command()
def list(days: int = 7):
    """列出未来 N 天的事件"""
    tool = CalendarTool()
    events = tool.list_events(days)
    
    table = Table(title=f"Events for next {days} days")
    table.add_column("Time", style="cyan")
    table.add_column("Calendar", style="magenta")
    table.add_column("Title", style="green")
    
    for e in events:
        table.add_row(f"{e['start']} -> {e['end']}", e['calendar'], e['title'])
    
    rprint(table)

@app.command()
def todo_lists():
    """列出所有待办列表"""
    tool = TodoTool()
    lists = tool.get_lists()
    rprint(f"[bold green]Available Todo Lists:[/bold green]")
    for l in lists:
        rprint(f"- {l}")

@app.command()
def todo_tasks(list_name: str = typer.Option(None, "--list", "-l", help="指定列表名称")):
    """列出待办事项"""
    tool = TodoTool()
    tasks = tool.list_tasks(list_name)
    
    table = Table(title=f"Tasks in {list_name or 'All Lists'}")
    table.add_column("List", style="magenta")
    table.add_column("Task", style="green")
    table.add_column("Due", style="yellow")
    
    for t in tasks:
        table.add_row(t['list'], t['title'], t['due'] or "")
    
    rprint(table)

@app.command()
def capture(text: str):
    """解析自然语言，生成执行计划 (Dry-run)"""
    try:
        rprint(f"[bold blue]Analyzing:[/bold blue] {text}")
        plan = capture_plan(text)
        
        rprint("\n[bold yellow]Proposed Plan (Dry Run):[/bold yellow]")
        rprint(json.dumps(plan, indent=2, ensure_ascii=False))
        rprint("\nRun [bold green]backend commit[/bold green] to execute this plan.")
        
    except Exception as e:
        rprint(f"[bold red]Error:[/bold red] {e}")

@app.command()
def breakdown(text: str):
    """拆解复杂任务为多个待办 (Dry-run)"""
    try:
        rprint(f"[bold blue]Analyzing for breakdown:[/bold blue] {text}")
        plan = breakdown_plan(text)

        rprint("\n[bold yellow]Proposed Breakdown Plan (Dry Run):[/bold yellow]")
        rprint(json.dumps(plan, indent=2, ensure_ascii=False))
        rprint("\nRun [bold green]backend commit[/bold green] to execute this plan.")
    except Exception as e:
        rprint(f"[bold red]Error:[/bold red] {e}")

@app.command()
def commit():
    """执行上一次生成的计划"""
    try:
        plan = load_plan()
        if not plan:
            rprint("[bold red]No pending plan found.[/bold red] Run 'capture' first.")
            return
        rprint(f"[bold blue]Executing {len(plan)} actions...[/bold blue]")
        result = commit_plan()
        if not result.get("ok"):
            raise RuntimeError(result.get("error"))
        rprint("[bold green]All actions completed successfully.[/bold green]")
    except Exception as e:
        rprint(f"[bold red]Execution failed:[/bold red] {e}")

@app.command()
def review(
    log_dir: Path = typer.Option(None, "--log-dir", help="Obsidian 日志目录"),
):
    """生成前一日复盘并写入 Obsidian Log 目录"""
    target_date = datetime.date.today() - datetime.timedelta(days=1)
    output_path = generate_daily_review(
        target_date=target_date,
        log_dir=log_dir or OBSIDIAN_LOG_DIR
    )
    rprint(f"[bold green]Review saved:[/bold green] {output_path}")


def _seconds_to_hm(seconds: int) -> str:
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    return f"{hours}h {minutes}m"


@app.command()
def aw_not_afk(
    date: str = typer.Option(None, "--date", help="日期 (YYYY-MM-DD)，默认今天"),
    watch: bool = typer.Option(False, "--watch", help="每隔 interval 秒刷新"),
    interval: int = typer.Option(60, "--interval", help="刷新间隔（秒）"),
):
    """统计单日内最长一次 not-AFK 时长"""
    target_date = datetime.date.today()
    if date:
        target_date = datetime.date.fromisoformat(date)

    def run_once() -> None:
        result = longest_not_afk_for_date(target_date)
        if not result.get("ok"):
            rprint(f"[bold red]AW error:[/bold red] {result.get('error')}")
            return
        seconds = int(result.get("seconds", 0))
        start = result.get("start") or "-"
        end = result.get("end") or "-"
        rprint(
            f"[bold green]Longest not-AFK:[/bold green] {_seconds_to_hm(seconds)} "
            f"({seconds}s) | {start} -> {end}"
        )

    if watch:
        rprint(
            f"[bold blue]Watching {target_date} every {interval}s...[/bold blue] "
            "Press Ctrl+C to stop."
        )
        try:
            while True:
                run_once()
                time.sleep(interval)
        except KeyboardInterrupt:
            rprint("[bold yellow]Stopped.[/bold yellow]")
    else:
        run_once()


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", "--host", help="API 监听地址"),
    port: int = typer.Option(3078, "--port", help="API 监听端口"),
):
    """启动本地 FastAPI 服务（给 Tauri UI 调用）"""
    import uvicorn
    from backend.api.app import app as api_app

    uvicorn.run(api_app, host=host, port=port, log_level="info")

if __name__ == "__main__":
    app()
