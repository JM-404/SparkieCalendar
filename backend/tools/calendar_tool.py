import datetime
import subprocess
import shutil
import json
from typing import List, Dict, Optional

class CalendarTool:
    def __init__(self):
        if not shutil.which("icalBuddy"):
            raise RuntimeError("❌ 未找到 icalBuddy。请先运行: brew install ical-buddy")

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
            # 用户点击“取消”通常会抛出 error -128，导致 exit code 非 0
            if "User canceled" in e.stderr or "error -128" in e.stderr:
                raise RuntimeError("用户取消了操作")
            raise RuntimeError(f"AppleScript 执行失败: {e.stderr}")

    def get_calendars(self) -> List[str]:
        """获取所有可用的日历名称"""
        # 改用 osascript 获取，因为 icalBuddy 可能返回空
        script = 'tell application "Calendar" to get name of calendars'
        try:
            output = self._run_osascript(script)
            return [x.strip() for x in output.split(',')] if output else []
        except Exception as e:
            print(f"Error getting calendars: {e}")
            return []

    def list_events(self, days: int = 7) -> List[Dict]:
        """列出未来 N 天的事件"""
        # 使用 icalBuddy 获取事件
        # 格式化输出以便解析：-nc (无日历头), -n (无相对日期), -sd (分离日期), -ld (长日期格式)
        # -b "BULLET:" 自定义项目符号以便分割
        cmd = [
            "icalBuddy",
            "-nc", "-n", "-sd", "-ld",
            "-b", "EVENT_ITEM:", 
            "-eep", "notes,location", # 排除不需要的属性以简化输出
            f"eventsToday+{days}"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        raw_output = result.stdout
        
        # 简单的解析逻辑 (icalBuddy 输出是人类可读的，解析起来略麻烦，这里做 MVP 适配)
        # 典型输出:
        # 2023-10-27:
        # EVENT_ITEM:Title (CalendarName)
        #     14:00 - 15:00
        
        result = []
        current_date = None
        
        for line in raw_output.split('\n'):
            line = line.strip()
            if not line:
                continue
            
            # 这是一个非常粗糙的解析，仅用于 MVP 展示
            if line.startswith("EVENT_ITEM:"):
                # 提取标题和日历
                content = line.replace("EVENT_ITEM:", "")
                # icalBuddy 默认格式是 "Title (Calendar)"
                title = content
                cal_name = "Unknown"
                if "(" in content and content.endswith(")"):
                    parts = content.rsplit("(", 1)
                    title = parts[0].strip()
                    cal_name = parts[1][:-1]
                
                result.append({
                    "title": title,
                    "calendar": cal_name,
                    "start": current_date or "Unknown", # icalBuddy 的时间在下一行，这里简化处理
                    "end": "",
                    "notes": "From icalBuddy"
                })
            elif line[0].isdigit() and line.endswith(":"):
                current_date = line[:-1]
            elif " - " in line and result:
                # 尝试补全上一条记录的时间
                # line 可能是 "14:00 - 15:00"
                time_part = line
                if current_date:
                    result[-1]["start"] = f"{current_date} {time_part.split(' - ')[0]}"
                    result[-1]["end"] = f"{current_date} {time_part.split(' - ')[1]}"

        return result

    def list_events_for_date(self, target_date: datetime.date) -> List[Dict]:
        """列出某一天的事件"""
        date_str = target_date.strftime("%Y-%m-%d")
        cmd = [
            "icalBuddy",
            "-nc", "-n", "-sd", "-ld",
            "-b", "EVENT_ITEM:",
            "-eep", "notes,location",
            f"eventsFrom:{date_str} to:{date_str}"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        raw_output = result.stdout

        parsed = []
        current_date = None
        for line in raw_output.split('\n'):
            line = line.strip()
            if not line:
                continue

            if line.startswith("EVENT_ITEM:"):
                content = line.replace("EVENT_ITEM:", "")
                title = content
                cal_name = "Unknown"
                if "(" in content and content.endswith(")"):
                    parts = content.rsplit("(", 1)
                    title = parts[0].strip()
                    cal_name = parts[1][:-1]

                parsed.append({
                    "title": title,
                    "calendar": cal_name,
                    "start": current_date or date_str,
                    "end": "",
                    "notes": "From icalBuddy"
                })
            elif line[0].isdigit() and line.endswith(":"):
                current_date = line[:-1]
            elif " - " in line and parsed:
                time_part = line
                parsed[-1]["start"] = f"{current_date} {time_part.split(' - ')[0]}"
                parsed[-1]["end"] = f"{current_date} {time_part.split(' - ')[1]}"

        return parsed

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

    def add_event(self, 
                  title: str, 
                  start_dt: datetime.datetime, 
                  end_dt: datetime.datetime, 
                  calendar_name: str, 
                  notes: str = "") -> Dict:
        """
        使用 osascript 添加事件，并弹出确认窗口。
        """
        
        script = f"""
        set calName to "{calendar_name}"
        set eventTitle to "{title}"
        set eventNotes to "{notes}"
        
        {self._get_applescript_date(start_dt, "startDate")}
        {self._get_applescript_date(end_dt, "endDate")}
        
        -- 1. 弹出确认窗口
        tell application "System Events"
            display dialog "即将添加日程：" & return & return & "📅 日历: " & calName & return & "📝 标题: " & eventTitle & return & "⏰ 时间: " & (startDate as string) & " 至 " & (endDate as string) buttons {{"取消", "确认添加"}} default button "确认添加" with icon note
        end tell
        
        -- 2. 执行写入
        tell application "Calendar"
            set theCal to first calendar whose name is calName
            set newEvent to make new event at theCal with properties {{summary:eventTitle, start date:startDate, end date:endDate, description:eventNotes}}
            return id of newEvent
        end tell
        """
        
        # 执行脚本
        event_id = self._run_osascript(script)
        
        return {
            "id": event_id,
            "title": title,
            "calendar": calendar_name,
            "start": start_dt.isoformat(),
            "end": end_dt.isoformat()
        }

    def delete_event(self, title: str, start_dt: datetime.datetime, calendar_name: str) -> str:
        """删除事件（需精确匹配标题和开始时间）"""
        script = f"""
        set calName to "{calendar_name}"
        set targetTitle to "{title}"
        
        {self._get_applescript_date(start_dt, "targetStart")}
        
        tell application "System Events"
            display dialog "⚠️ 确认删除日程？" & return & return & "📅 日历: " & calName & return & "📝 标题: " & targetTitle & return & "⏰ 开始时间: " & (targetStart as string) buttons {{"取消", "确认删除"}} default button "取消" with icon stop
        end tell

        tell application "Calendar"
            set theCal to first calendar whose name is calName
            set matches to (every event of theCal whose summary is targetTitle and start date is targetStart)
            if (count of matches) is 0 then error "No matching event found."
            
            repeat with e in matches
                delete e
            end repeat
            return "Deleted"
        end tell
        """
        return self._run_osascript(script)

    def update_event(self, 
                     calendar_name: str, 
                     old_title: str, 
                     old_start_dt: datetime.datetime,
                     new_title: str = None,
                     new_start_dt: datetime.datetime = None,
                     new_end_dt: datetime.datetime = None) -> str:
        """更新事件（需精确匹配旧标题和旧开始时间）"""
        
        # 构建更新部分的脚本
        update_script = ""
        if new_title:
            update_script += f'set summary of e to "{new_title}"\n'
        if new_start_dt:
            update_script += f'{self._get_applescript_date(new_start_dt, "newStart")}\n'
            update_script += 'set start date of e to newStart\n'
        if new_end_dt:
            update_script += f'{self._get_applescript_date(new_end_dt, "newEnd")}\n'
            update_script += 'set end date of e to newEnd\n'
            
        if not update_script:
            return "No changes requested."

        script = f"""
        set calName to "{calendar_name}"
        set targetTitle to "{old_title}"
        
        {self._get_applescript_date(old_start_dt, "targetStart")}
        
        tell application "System Events"
            display dialog "🔄 确认更新日程？" & return & return & "📝 原标题: " & targetTitle & return & "⏰ 原时间: " & (targetStart as string) buttons {{"取消", "确认更新"}} default button "确认更新" with icon note
        end tell

        tell application "Calendar"
            set theCal to first calendar whose name is calName
            set matches to (every event of theCal whose summary is targetTitle and start date is targetStart)
            if (count of matches) is 0 then error "No matching event found."
            
            repeat with e in matches
                {update_script}
            end repeat
            return "Updated"
        end tell
        """
        return self._run_osascript(script)
