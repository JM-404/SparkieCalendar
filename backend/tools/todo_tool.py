import datetime
import subprocess
from typing import List, Dict, Optional

from dateutil import parser as date_parser

class TodoTool:
    def __init__(self):
        pass

    def _run_osascript(self, script: str) -> str:
        """运行 AppleScript 并返回输出"""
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
                raise RuntimeError("用户取消了操作")
            raise RuntimeError(f"AppleScript 执行失败: {e.stderr}")

    def _get_applescript_date(self, dt: datetime.datetime, var_name: str) -> str:
        """生成 AppleScript 日期对象代码"""
        return f"""
        set {var_name} to (current date)
        set year of {var_name} to {dt.year}
        set month of {var_name} to {dt.month}
        set day of {var_name} to {dt.day}
        set hours of {var_name} to {dt.hour}
        set minutes of {var_name} to {dt.minute}
        set seconds of {var_name} to 0
        """

    def get_lists(self) -> List[str]:
        """获取所有待办列表名称"""
        script = '''
        tell application "Reminders"
            set output to ""
            repeat with L in lists
                set output to output & (name of L) & return
            end repeat
            return output
        end tell
        '''
        try:
            output = self._run_osascript(script)
            return [x.strip() for x in output.strip().split('\n') if x.strip()]
        except Exception as e:
            print(f"Error getting lists: {e}")
            return []

    def list_tasks(self, list_name: str = None) -> List[Dict]:
        """列出未完成的待办事项"""
        # 使用 osascript 获取，替代 icalBuddy
        
        script = ""
        if list_name:
            # 简单的转义防止脚本注入
            safe_list_name = list_name.replace('"', '\\"')
            script = f'''
            set output to ""
            tell application "Reminders"
                try
                    set theList to first list whose name is "{safe_list_name}"
                    set rs to (every reminder in theList whose completed is false)
                    repeat with r in rs
                        set t to name of r
                        set d to due date of r
                        if d is missing value then
                            set dStr to "None"
                        else
                            set dStr to (d as string)
                        end if
                        set output to output & t & "|||" & "{safe_list_name}" & "|||" & dStr & return
                    end repeat
                on error
                    -- List might not exist
                end try
            end tell
            return output
            '''
        else:
            script = '''
            set output to ""
            tell application "Reminders"
                set allLists to lists
                repeat with L in allLists
                    set lName to name of L
                    set rs to (every reminder in L whose completed is false)
                    repeat with r in rs
                        set t to name of r
                        set d to due date of r
                        if d is missing value then
                            set dStr to "None"
                        else
                            set dStr to (d as string)
                        end if
                        set output to output & t & "|||" & lName & "|||" & dStr & return
                    end repeat
                end repeat
            end tell
            return output
            '''
            
        try:
            output = self._run_osascript(script)
            tasks = []
            if output:
                for line in output.strip().split('\n'):
                    if "|||" in line:
                        parts = line.split("|||")
                        if len(parts) >= 3:
                            tasks.append({
                                "title": parts[0],
                                "list": parts[1],
                                "status": "incomplete",
                                "due": parts[2] if parts[2] != "None" else None
                            })
            return tasks
        except Exception as e:
            print(f"Error listing tasks: {e}")
            return []

    def add_task(self, title: str, list_name: str, due_dt: Optional[datetime.datetime] = None, notes: str = "") -> str:
        """添加待办事项"""
        
        date_script = ""
        props = f'{{name:"{title}", body:"{notes}"}}'
        
        if due_dt:
            date_script = self._get_applescript_date(due_dt, "dueDate")
            props = f'{{name:"{title}", body:"{notes}", due date:dueDate}}'

        script = f"""
        set listName to "{list_name}"
        set todoTitle to "{title}"
        
        {date_script}
        
        tell application "System Events"
            display dialog "即将添加待办：" & return & return & "📋 列表: " & listName & return & "📝 标题: " & todoTitle buttons {{"取消", "确认添加"}} default button "确认添加" with icon note
        end tell
        
        tell application "Reminders"
            set theList to first list whose name is listName
            make new reminder at theList with properties {props}
        end tell
        """
        return self._run_osascript(script)

    def update_task(
        self,
        title: str,
        list_name: str,
        new_title: Optional[str] = None,
        new_list_name: Optional[str] = None,
        new_due_dt: Optional[datetime.datetime] = None,
        new_notes: Optional[str] = None,
        clear_due: bool = False,
    ) -> str:
        """更新待办事项（需精确匹配标题）"""
        if not (new_title or new_list_name or new_due_dt or new_notes or clear_due):
            return "No changes requested."

        date_script = ""
        if new_due_dt:
            date_script = self._get_applescript_date(new_due_dt, "newDueDate")

        update_lines = []
        if new_title:
            update_lines.append(f'set name of r to "{new_title}"')
        if new_notes is not None:
            update_lines.append(f'set body of r to "{new_notes}"')
        if new_due_dt:
            update_lines.append('set due date of r to newDueDate')
        if clear_due:
            update_lines.append('set due date of r to missing value')
        if new_list_name:
            update_lines.append(f'move r to list "{new_list_name}"')

        update_script = "\n                ".join(update_lines)

        script = f"""
        set listName to "{list_name}"
        set todoTitle to "{title}"
        set newListName to "{new_list_name or ''}"
        set newTitle to "{new_title or ''}"

        {date_script}

        tell application "System Events"
            display dialog "🔄 确认更新待办？" & return & return & "📋 列表: " & listName & return & "📝 标题: " & todoTitle buttons {{"取消", "确认更新"}} default button "确认更新" with icon note
        end tell

        tell application "Reminders"
            set theList to first list whose name is listName
            set rs to (every reminder in theList whose name is todoTitle)
            if (count of rs) is 0 then error "No matching reminder found."
            repeat with r in rs
                {update_script}
            end repeat
        end tell
        """
        return self._run_osascript(script)

    def complete_task(self, title: str, list_name: str) -> str:
        """标记待办为完成"""
        script = f"""
        set listName to "{list_name}"
        set todoTitle to "{title}"
        
        tell application "System Events"
            display dialog "✅ 确认完成待办？" & return & return & "📋 列表: " & listName & return & "📝 标题: " & todoTitle buttons {{"取消", "确认完成"}} default button "确认完成" with icon note
        end tell
        
        tell application "Reminders"
            set theList to first list whose name is listName
            set rs to (every reminder in theList whose name is todoTitle)
            if (count of rs) is 0 then error "No matching reminder found."
            repeat with r in rs
                set completed of r to true
            end repeat
        end tell
        """
        return self._run_osascript(script)

    def delete_task(self, title: str, list_name: str) -> str:
        """删除待办"""
        script = f"""
        set listName to "{list_name}"
        set todoTitle to "{title}"
        
        tell application "System Events"
            display dialog "⚠️ 确认删除待办？" & return & return & "📋 列表: " & listName & return & "📝 标题: " & todoTitle buttons {{"取消", "确认删除"}} default button "取消" with icon stop
        end tell
        
        tell application "Reminders"
            set theList to first list whose name is listName
            set rs to (every reminder in theList whose name is todoTitle)
            repeat with r in rs
                delete r
            end repeat
        end tell
        """
        return self._run_osascript(script)

    def list_completed_tasks_for_date(self, target_date: datetime.date) -> List[Dict]:
        """列出某天完成的待办事项"""
        start_dt = datetime.datetime.combine(target_date, datetime.time.min)
        end_dt = datetime.datetime.combine(target_date, datetime.time.max)

        date_script = (
            self._get_applescript_date(start_dt, "startDate")
            + self._get_applescript_date(end_dt, "endDate")
        )

        script = f"""
        set output to ""
        {date_script}
        tell application "Reminders"
            set allLists to lists
            repeat with L in allLists
                set lName to name of L
                set rs to (every reminder in L whose completed is true and completion date is greater than or equal to startDate and completion date is less than endDate)
                repeat with r in rs
                    set t to name of r
                    set c to completion date of r
                    if c is missing value then
                        set cStr to "None"
                    else
                        set cStr to (c as string)
                    end if
                    set output to output & t & "|||" & lName & "|||" & cStr & return
                end repeat
            end repeat
        end tell
        return output
        """

        try:
            output = self._run_osascript(script)
            tasks = []
            if output:
                for line in output.strip().split('\n'):
                    if "|||" in line:
                        parts = line.split("|||")
                        if len(parts) >= 3:
                            tasks.append({
                                "title": parts[0],
                                "list": parts[1],
                                "completed_at": parts[2] if parts[2] != "None" else None
                            })
            return tasks
        except Exception as e:
            print(f"Error listing completed tasks: {e}")
            return []

    def list_recent_completed_tasks(self, limit: int = 5, lookback_days: int = 30) -> List[Dict]:
        """列出最近完成的待办事项（默认 5 条）"""
        now = datetime.datetime.now()
        start_dt = now - datetime.timedelta(days=lookback_days)

        date_script = self._get_applescript_date(start_dt, "startDate")

        script = f"""
        set output to ""
        {date_script}
        tell application "Reminders"
            set allLists to lists
            repeat with L in allLists
                set lName to name of L
                set rs to (every reminder in L whose completed is true and completion date is greater than or equal to startDate)
                repeat with r in rs
                    set t to name of r
                    set c to completion date of r
                    if c is missing value then
                        set cStr to "None"
                    else
                        set cStr to (c as string)
                    end if
                    set output to output & t & "|||" & lName & "|||" & cStr & return
                end repeat
            end repeat
        end tell
        return output
        """

        try:
            output = self._run_osascript(script)
            tasks = []
            if output:
                for line in output.strip().split('\n'):
                    if "|||" in line:
                        parts = line.split("|||")
                        if len(parts) >= 3:
                            completed_at = None
                            if parts[2] != "None":
                                try:
                                    completed_at = date_parser.parse(parts[2])
                                except Exception:
                                    completed_at = None
                            tasks.append({
                                "title": parts[0],
                                "list": parts[1],
                                "completed_at": completed_at,
                            })
            tasks.sort(key=lambda t: t["completed_at"] or datetime.datetime.min, reverse=True)
            trimmed = tasks[:max(0, int(limit))]
            return [
                {
                    "title": t["title"],
                    "list": t["list"],
                    "completed_at": t["completed_at"].isoformat() if t["completed_at"] else None,
                }
                for t in trimmed
            ]
        except Exception as e:
            print(f"Error listing recent completed tasks: {e}")
            return []

    def list_completed_from_shortcut(self, shortcut_name: str = "JM · Done Today") -> List[Dict]:
        """通过快捷指令获取已完成事项列表（每行一个标题）"""
        safe_name = shortcut_name.replace('"', '\\"')
        script = f'''
        tell application "Shortcuts Events"
            run the shortcut named "{safe_name}"
        end tell
        '''
        try:
            output = self._run_osascript(script)
            tasks = []
            if output:
                for line in output.splitlines():
                    title = line.strip()
                    if not title:
                        continue
                    tasks.append({
                        "title": title,
                        "list": shortcut_name,
                        "completed_at": None,
                    })
            return tasks
        except Exception as e:
            print(f"Error running shortcut {shortcut_name}: {e}")
            return []
