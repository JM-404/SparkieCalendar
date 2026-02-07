import json
import datetime
from typing import List, Dict, Any, Union
from openai import OpenAI
from backend.config import VAPI_BASE_URL, VAPI_API_KEY, VAPI_MODEL
from backend.config import USER_PREFS_FILE

client = OpenAI(
    api_key=VAPI_API_KEY,
    base_url=VAPI_BASE_URL
)

def parse_event_with_llm(text: str, available_calendars: List[str]) -> Dict[str, Any]:
    """
    使用 LLM 解析自然语言为结构化事件数据。
    """
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S %A")
    
    system_prompt = f"""
    You are a smart calendar assistant.
    Current Time: {now_str}
    Available Calendars: {json.dumps(available_calendars)}
    
    Task: Parse the user's input into a JSON object for creating a calendar event.
    
    Rules:
    1. Extract 'title', 'start_time', 'end_time', 'calendar_name', 'notes'.
    2. 'start_time' and 'end_time' must be in 'YYYY-MM-DD HH:MM' format.
    3. If no duration is specified, default to 1 hour.
    4. If 'calendar_name' is not specified or fuzzy, pick the best match from Available Calendars. If unsure, use the first one.
    5. If the input is not about creating an event, return {{"error": "Not an event request"}}.
    6. Output ONLY raw JSON, no markdown blocks.
    
    Example Output:
    {{
        "title": "Meeting with Bob",
        "start_time": "2023-10-27 14:00",
        "end_time": "2023-10-27 15:00",
        "calendar_name": "Work",
        "notes": "Discuss project X"
    }}
    """

    try:
        response = client.chat.completions.create(
            model=VAPI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            temperature=0
        )
        content = response.choices[0].message.content.strip()
        
        # 清理可能的 markdown 标记
        if content.startswith("```json"):
            content = content[7:]
        elif content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
            
        return json.loads(content.strip())
    except Exception as e:
        # 在实际生产中建议记录日志，这里简单打印
        print(f"LLM Call Error: {e}")
        return {"error": str(e)}


def _strip_markdown_json(raw: str) -> str:
    content = raw.strip()
    if content.startswith("```json"):
        content = content[7:]
    elif content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    return content.strip()


def parse_actions_with_llm(
    text: str,
    available_calendars: List[str],
    available_lists: List[str],
) -> Dict[str, Any]:
    """
    使用 LLM 解析自然语言为可执行 actions 列表。
    """
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S %A")

    system_prompt = f"""
    You are a smart calendar & todo assistant.
    Current Time: {now_str}
    Available Calendars: {json.dumps(available_calendars, ensure_ascii=False)}
    Available Todo Lists: {json.dumps(available_lists, ensure_ascii=False)}

    Task: Parse the user's input into a JSON object with an 'actions' array.

    Output format (ONLY raw JSON):
    {{
      "actions": [
        {{
          "type": "add_calendar_event",
          "payload": {{
            "title": "...",
            "start": "YYYY-MM-DD HH:MM",
            "end": "YYYY-MM-DD HH:MM",
            "calendar": "...",
            "notes": "..."
          }}
        }}
      ]
    }}

    Allowed action types:
    - add_calendar_event
    - edit_calendar_event (needs old_title + old_start)
    - delete_calendar_event (needs title + start)
    - add_todo
    - edit_todo (needs title + list)
    - complete_todo (needs title + list)
    - delete_todo (needs title + list)

    Rules:
    1. Use ISO time format 'YYYY-MM-DD HH:MM' for all times.
    2. If no duration is specified for a calendar event, default to 1 hour.
    3. If the user implies a calendar (e.g. "工作/家庭/个人日历/在X日历"), pick the closest match from Available Calendars.
    4. For calendar events, ALWAYS set payload.calendar to one of Available Calendars (exact name). Do NOT put calendar info into notes.
    5. If the user says "放到X列表/加入X清单/放在X", pick the closest match from Available Todo Lists.
    6. For todos, ALWAYS set payload.list to one of Available Todo Lists (exact name). Do NOT put list info into notes.
    7. If calendar/list is not specified, choose the best match from available options. If unsure, use the first one.
    8. For edit actions, include only fields that change: new_title, new_start, new_end, new_list, new_due, new_notes.
    9. For edit_todo, include clear_due: true if the user explicitly wants to remove due date.
    10. If the user requests a recurring calendar event within a clear, bounded range (e.g. "接下来一周每天", "未来7天", "next 5 days"),
        expand into multiple add_calendar_event actions (one per occurrence). Keep each occurrence as a separate action.
    11. If the recurrence is unbounded or ambiguous, ask for clarification by returning {{"error": "Need recurrence range"}}.
    12. If the input is not actionable, return {{"error": "Not an actionable request"}}.
    13. Output ONLY raw JSON, no markdown blocks.
    """

    try:
        response = client.chat.completions.create(
            model=VAPI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            temperature=0
        )
        content = _strip_markdown_json(response.choices[0].message.content)
        data: Union[Dict[str, Any], List[Dict[str, Any]]] = json.loads(content)
        if isinstance(data, list):
            return {"actions": data}
        return data
    except Exception as e:
        print(f"LLM Call Error: {e}")
        return {"error": str(e)}


def breakdown_tasks_with_llm(
    text: str,
    available_lists: List[str],
) -> Dict[str, Any]:
    """
    使用 LLM 将长任务拆解为可执行的 todo 列表。
    """
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S %A")
    try:
        user_prefs = USER_PREFS_FILE.read_text(encoding="utf-8")
    except Exception:
        user_prefs = ""

    system_prompt = f"""
    You are a task decomposition assistant.
    Current Time: {now_str}
    Available Todo Lists: {json.dumps(available_lists, ensure_ascii=False)}
    User Preferences:
    {user_prefs}

    Task: Break down the user's input into a list of todo items.

    Output format (ONLY raw JSON):
    {{
      "actions": [
        {{
          "type": "add_todo",
          "payload": {{
            "title": "...",
            "list": "...", //你选择的list应当是与user_text内容最相关的list;
            "due": "YYYY-MM-DD HH:MM",
            "notes": "..."
          }},
          "fixed_due": false
        }}
      ]
    }}

    Rules:
    1. Split into 5-12 concise, actionable items if possible.
    2. If a part cannot be further split, keep it as a single todo item.
    3. If there is an overall deadline (e.g. "2月5日前"), include that deadline on each item but set "fixed_due": false.
    4. If a subtask has an explicit deadline, set "fixed_due": true.
    5. Use list names EXACTLY from Available Todo Lists; always set payload.list.
    6. Keep titles short; avoid markdown numbering in title unless it's meaningful.
    7. If no actionable breakdown is possible, return {{"error": "Not actionable"}}.
    8. Output ONLY raw JSON, no markdown blocks.
    """

    try:
        response = client.chat.completions.create(
            model=VAPI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            temperature=0
        )
        content = _strip_markdown_json(response.choices[0].message.content)
        data = json.loads(content)
        return data
    except Exception as e:
        print(f"LLM Call Error: {e}")
        return {"error": str(e)}
