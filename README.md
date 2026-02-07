# SparkieCalendar

SparkieCalendar 是一个面向个人效率的本地助手：
- 桌面端：Tauri + Vue
- 后端能力层：FastAPI + Python
- 能力：自然语言生成日历/待办动作、Dashboard 汇总、每日复盘

## 功能
- 自然语言解析成 `calendar/todo` 执行动作（支持先 dry-run，再 commit）
- 今日 Dashboard（事件、已完成待办、ActivityWatch 摘要）
- 复盘生成并写入 Obsidian 日志目录
- 全本地运行，默认绑定 `127.0.0.1:3078`

## 技术栈
- Desktop: Tauri 2 (Rust)
- Frontend: Vue 3 + Vite + TypeScript
- Backend: FastAPI + Typer
- LLM SDK: OpenAI Python SDK（兼容 OpenAI / OpenAI-compatible API）

## 运行环境
- macOS（依赖系统 Calendar/Reminders 权限）
- Python 3.11+
- Node.js 18+
- Rust + Cargo（Tauri 开发）

## 快速启动
```bash
./start.sh
```

`start.sh` 会：
1. 使用 `.venv/bin/python3`（或 `JM_AGENT_PYTHON`）
2. 自动安装前端依赖（首次）
3. 启动 Tauri 开发环境（并拉起本地 API）

## 手动启动（可选）
```bash
# 1) 后端 API
python -m backend.cli serve --host 127.0.0.1 --port 3078

# 2) 前端（仅 Dashboard 开发时）
cd dashboard
npm install
npm run dev

# 3) Tauri（桌面壳）
cd floating
cargo tauri dev
```

## API 配置（建议）
项目支持两种方式读取 API 配置：
- 环境变量（优先）：`OPENAI_API_KEY` / `OPENAI_BASE_URL` / `OPENAI_MODEL`
- 本地 YAML：`config.local.yaml`

先复制模板：
```bash
cp config.example.yaml config.local.yaml
```

然后编辑 `config.local.yaml`，填入你自己的配置。示例模板见：`config.example.yaml`。

## 不上传私密配置
仓库已配置忽略：
- `config.local.yaml`
- `.env*`
- 本地日志与构建产物（`data/logs/`, `floating/target/`, `dashboard/node_modules/` 等）

## 常用命令
```bash
# 查看日历列表
python -m backend.cli calendars

# 查看未来 7 天事件
python -m backend.cli list --days 7

# 解析自然语言（不执行）
python -m backend.cli capture "明天下午两点和 Bob 开会"

# 执行上一次计划
python -m backend.cli commit

# 生成昨日复盘
python -m backend.cli review
```

## 目录结构
```text
SparkieCalendar/
├─ backend/        # FastAPI + CLI + orchestrator + tools
├─ dashboard/      # Vue dashboard
├─ floating/       # Tauri desktop shell
├─ data/           # 本地计划/复盘/日志数据
├─ DevelopDoc/     # PRD / 设计文档
├─ config.example.yaml
└─ start.sh
```

## 安全说明
- 不要把真实 API key 写死在代码里。
- 不要提交 `config.local.yaml` / `.env` 到 GitHub。
- 如果 key 曾经泄漏，请立即在服务商控制台吊销并更换。
