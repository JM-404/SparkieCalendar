# JM Calendar & Todo Agent (MVP) — PRD

## 0. 文档信息
- 产品名称：JM Calendar & Todo Agent（暂定：SparkieCalendar / JM-Flow）
- 版本：MVP v0.1
- 负责人：JM
- 平台：macOS（必须，依赖本地 EventKit 写入 iCloud 日历/提醒事项）
- 目标用户：JM（单用户，自用；未来可扩展小范围分享）
- 交付形态：Python 本地 CLI + 本地数据存储（sqlite/jsonl）  
  - 可选：后续增加本地 Web UI（非 MVP）

---

## 1. 背景与问题定义
JM 的任务与项目并行度高（Sparkie / Valar / Agent Assistant / ColorBench 等），主要痛点：
1) 任务输入来源分散（聊天/脑内/Obsidian log/临时口述），无法稳定落地到“可执行”的待办与日程；
2) 待办缺乏结构化字段（截止时间、优先级、预估时长、项目归属、能量要求），导致排程困难；
3) 缺少复盘闭环：无法基于真实使用行为（ActivityWatch）与任务完成情况调整日程策略；
4) 需要一个能持续迭代的“个人执行系统”，而不是一次性计划表。

---

## 2. 产品目标（MVP）
### 2.1 北极星目标
让 JM 能用一句自然语言，把任务稳定写入 iCloud Reminders（带截止时间/提醒/清单归类），并能在每天产生可执行的“今日计划建议”与“复盘记录”。

### 2.2 MVP 成功标准（可度量）
- ✅ 任务落地率：JM 的口述/输入任务 ≥ 80% 能成功转成 Reminders 待办（含 due/list）
- ✅ 误写率：写入错误（清单/时间/标题）≤ 5%（通过 dry-run + confirm 控制）
- ✅ 每日复盘：每天生成 1 条 Obsidian 日志（自动写入或打印可复制）≥ 5 天/周
- ✅ 可靠性：EventKit 写入成功率 ≥ 98%（失败必须有明确错误与回滚策略）

---

## 3. MVP 范围（In Scope / Out of Scope）

### 3.1 In Scope（MVP 必做）
1) **自然语言 → 结构化任务**（解析标题、清单 list、截止 due、优先级、时长、标签）
2) **写入 Reminders**（创建/查询/修改/标记完成/删除）
3) **读取日历与待办**（今日事件、未来 N 天事件；未完成待办）
4) **今日建议（Plan Suggestion）**
   - 基于“今天空档 + 近期截止待办 + 预估时长”的轻量规则，生成安排建议（先建议，不强制写日历）
5) **每日复盘（Review）**
   - 读取 ActivityWatch 导出（json）+ Reminders 完成情况
   - 生成简短复盘文本并写入 Obsidian（或输出到终端）
6) **审计与可追溯**
   - 所有 agent 行为产生 log（plan/commit/结果），可定位错误与重放

### 3.2 Out of Scope（MVP 不做）
- ActivityWatch 实时抓取（先用导出 json；后续接 API）
- 复杂个性化调度（机器学习/长期画像）——留接口

---

## 4. 用户故事（User Stories）

### 4.1 Capture：一句话添加待办
- 作为 JM，我想输入：
  - “今天17点前把Sparkie的10人测试名单整理好”
  - “明天下午做消融实验模块，预计2小时”
  Agent 能输出解析结果并写入 Reminders 对应清单。
- 验收：
  - 标题准确、due 正确、list 正确、可选 alarm 正确

### 4.2 Edit：修改待办
- 作为 JM，我想把某个待办的 due 从 16:00 改到 19:00，或改标题、改清单。
- 验收：能按 id 或关键词定位并修改成功

### 4.3 Today：生成今日计划建议
- 作为 JM，我想在早上执行 `today`：
  Agent 读取今日日历空档 + 未完成任务 + 截止紧急程度，
  输出建议安排（如 2-4 个 block），并给出“是否写入日历”的可选操作。
- 验收：建议明确可执行；优先处理 hard deadline；避免过度安排

### 4.4 Review：每日复盘 + 活力值（初版）
- 作为 JM，我想每天晚上执行 `review`：
  Agent 读取 ActivityWatch 导出 + 今日完成的待办，
  输出/写入 Obsidian 一段复盘，并给出简易活力值（0-100）与休息建议。
- 验收：复盘能对齐事实数据；建议不鸡汤、可执行

### 4.5 Project：基于 Obsidian 项目页拆解任务（MVP 可做简版）
- 作为 JM，我想输入“把 Agent Assistant 的消融实验功能拆解成最小 todo”：
  Agent 读取指定 Obsidian 项目页，生成 5-12 条最小步骤 todo，并写入 Reminders。
- 验收：每条 todo 可交付；顺序合理；与项目页上下文一致

---

## 5. 功能需求（Functional Requirements）

### 5.1 CLI 命令集合（MVP）
- `jm_agent capture "<text>" [--dry-run]`
  - 输出解析后的 actions JSON（默认 dry-run，必须二次确认）
- `jm_agent commit`
  - 执行上一轮 capture 生成的 actions（写入/修改/删除）
- `jm_agent today [--days 1]`
  - 输出今日建议安排；可附带 `--write-calendar`（非默认）
- `jm_agent list [--list "<name>"] [--days N]`
  - 列出未完成提醒事项
- `jm_agent edit --id <rid> [--title ...] [--due ...] [--list ...]`
- `jm_agent done --id <rid> --on 0|1`
- `jm_agent review --aw-export <path> --obsidian-vault <path>`
  - 生成复盘并写入 Obsidian daily note
- `jm_agent project --page "<project.md>" --task "<new requirement>" [--write]`
  - 读取项目页拆解（MVP 可只支持指定文件路径）

> 说明：所有写操作必须支持 dry-run + confirm 模式（默认不写）

---

## 6. 非功能需求（Non-Functional Requirements）

### 6.1 可靠性
- EventKit 写入失败必须返回明确原因（权限/日历不存在/字段非法）
- 对关键动作提供回滚信息（至少记录被修改项的旧值）

### 6.2 可测试性
- Tools 层必须“可单测”：解析、字段映射、时间处理、去重策略
- 对 EventKit 写入封装 mock 入口（本地集成测试可选）

### 6.3 可观测性
- 每次调用生成：
  - `plan.json`（模型解析结果）
  - `actions.jsonl`（执行动作流水）
  - `result.jsonl`（执行结果）
  - `errors.log`

### 6.4 代码规范（必须）
- 模块化：`orchestrator/ tools/ memory/ cli/`
- 函数短小、命名清晰、类型标注（Python typing）
- 统一日志（loguru 或标准 logging）
- 统一时间格式：`YYYY-MM-DD HH:MM`（本地时区）
- 任何写入前先做校验（schema validation），失败不执行

---

## 7. 技术方案（MVP Architecture）

### 7.1 目录结构建议

jm_agent/
README.md
PRD.md
pyproject.toml
src/jm_agent/
cli.py
orchestrator/
planner.py        # LLM parsing -> plan (actions)
executor.py       # commit actions -> Tool calls
schemas.py        # Pydantic schemas
prompts.py
tools/
reminders_tool.py # EventKit reminders CRUD
calendar_tool.py  # EventKit calendar read/write (optional)
obsidian_tool.py  # read/write markdown
aw_tool.py        # parse ActivityWatch export
scheduler_tool.py # heuristics for today plan
memory/
store.py          # sqlite or jsonl store
models.py
utils/
time.py
logging.py
data/
jm_agent.db
logs/

### 7.2 Tool 接口规范（统一）
所有工具返回统一结构：
```json
{
  "ok": true,
  "tool": "reminders.add",
  "input": {...},
  "output": {...},
  "error": null
}
```

### 7.3 Actions Schema（核心）

Planner 输出 actions[]，每条 action 结构：
	•	type: "add_reminder" | "edit_reminder" | "mark_done" | "delete_reminder" | "add_calendar_event" | ...
	•	payload: 具体字段（title/list/due/alarm/notes/priority/…）
	•	idempotency_key: 用于防重复写入
	•	rationale: 简短理由（方便 debug）

⸻

8. 关键策略（MVP 必须明确）

8.1 默认安全策略（防误写）
	•	默认 capture 只 dry-run，用户执行 commit 才写入
	•	同一条输入在 10 分钟内重复 commit，应通过 idempotency_key 防止重复创建

8.2 时间解析策略
	•	MVP 支持：明确时间（“今天16:00”“明天17点前”“1月25日 16:00”）
	•	相对词（“下午”“晚上”）采用默认映射：
	•	上午=09:00，下午=15:00，晚上=20:00（可配置）
	•	若用户未给截止时间：
	•	默认加到 “收集箱” 清单，并标注 needs_scheduling=true

8.3 清单映射策略
	•	维护一个 config：关键词 → list
	•	Sparkie/面试/候选人 → “Sparkie”
	•	论文/实验/消融 → “科研”
	•	生活/吃饭/运动 → “生活”
	•	若无法判断：使用默认 list（如“个人/收集箱”）

⸻

9. 复盘与活力值（MVP 简版）

9.1 输入数据
	•	ActivityWatch export json（用户指定路径）
	•	今日完成的 reminders（completed=true & completedDate in today）

9.2 输出（写入 Obsidian）
	•	今日完成：
	•	完成了哪些 todo（数量/重点）
	•	今日行为摘要（来自 AW）：
	•	深度工作时长（在 IDE/terminal/论文阅读的累计）
	•	切换次数或碎片化代理指标（窗口/app 切换）
	•	夜间使用（23:30 后屏幕时长）
	•	活力值（0-100，解释性强）：
	•	基线 100
	•	夜间屏幕 -20
	•	连续工作 > 2h 无休息 -15
	•	深度工作 2-4h +5（奖励）
	•	娱乐占比过高 -10
	•	建议（最多 3 条）：
	•	“明天上午安排 1 块 90min deep work”
	•	“晚间不安排重任务”
	•	“插入 15min 走动休息”

⸻

10. 里程碑与交付（Milestones）

M0
	•	Repo 骨架 + EventKit Reminders CRUD 工具稳定（已验证可写入）

M1
	•	capture -> plan.json（LLM 输出结构化 actions）
	•	commit 执行 actions 写入 reminders
	•	list/edit/done/delete 全跑通

M2
	•	today：读取今日日历 + 近期 due todos -> 输出建议安排（文本）

M3
	•	review：解析 ActivityWatch export + todo 完成 -> 生成 Obsidian 复盘

M4
	•	project：读取项目页拆解 -> 写 todo -> 回写项目页

⸻

11. 风险与对策
	1.	权限风险：EventKit 需要日历/提醒事项权限
	•	对策：启动时检测权限；给出清晰引导（系统设置路径）
	2.	误解析风险：自然语言时间/清单归类错
	•	对策：默认 dry-run + commit；保留可编辑输出
	3.	数据源不稳定：ActivityWatch 导出格式差异
	•	对策：先支持固定 export schema；对未知字段容错
	4.	过度自动化引发反感
	•	对策：MVP 只建议不强塞日历；任何写入必须确认

⸻

12. Open Questions（待定）
	•	默认 Reminders 清单命名与映射表（JM 提供）
	•	Obsidian vault 路径与 daily note 命名规则（JM 确定）
	•	ActivityWatch export 的标准路径与频率（每天导出？自动拷贝？）
	•	是否需要把 todo 同步生成 calendar timeblock（V2 再决定）

⸻
）