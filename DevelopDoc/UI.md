# SparkieCalendar UI 设计与实现进度（Tauri + Vue + FastAPI）

## 当前状态（已完成）
- **技术选型**：Tauri v2 + Vue 3 + Vite；FastAPI 作为本地能力层
- **后端 API**：已新增最小 FastAPI 服务（端口 `127.0.0.1:3078`）
  - `GET /health`
  - `GET /activity/today`
  - `GET /activity/date?date=YYYY-MM-DD`
  - `GET /calendar/today`
  - `GET /calendar/date?date=YYYY-MM-DD`
  - `GET /todo/completed?date=YYYY-MM-DD`
  - `POST /review/generate` body: `{ "date": "YYYY-MM-DD" }`
- **Tauri 进程管理**：
  - 启动时自动拉起 `python -m jm_agent.cli serve --host 127.0.0.1 --port 3078`
  - 关闭时 kill 子进程
- **窗口与快捷键**：
  - 主窗口（main）
  - 悬浮窗（floating，默认隐藏）
  - 顶部小窗提示（mini，默认显示）
  - 全局快捷键：`CmdOrCtrl+Shift+/` 切换悬浮窗
- **UI 骨架**：
  - `src-ui/` 内已初始化 Vite + Vue
  - `App.vue` 根据 `?window=main|floating|mini` 渲染不同界面
  - 预置了极简主面板占位与手绘悬浮窗占位

## UI 设计方向（已确定）
- **Dashboard（主面板）**：Apple HIG 极简系统面板
  - SF Pro / Inter
  - 8pt 网格
  - 轻描边或轻阴影卡片
  - 动效 150–220ms
- **悬浮窗（快速交互）**：Notion doodle 手绘便签风
  - 米白纸感背景 + 轻纸纹
  - 1.5–2px 单线条图标/边框
  - 轻微手绘抖动感
- **品牌一致性**：两者共享字体与颜色语义体系

## 项目结构（当前）
```
SparkieCalendar/
  DevelopDoc/
    UI.md
  src-tauri/
    tauri.conf.json
    src/main.rs
  src-ui/
    src/App.vue
    src/style.css
  src/jm_agent/
    api/app.py
```

## 下一步计划（UI 层）
1) **Dashboard 页面结构落地**
   - KPI 卡片（总时长/深度工作/会议/娱乐/完成任务）
   - Activity 分类图
   - 时间线视图
   - 日程列表 + 任务列表

2) **悬浮窗交互真正接入业务**
   - 输入框 + 实时预览
   - `/task` `/event` `/move` 指令解析
   - 对接后端接口 `/assistant/command`（待实现）

3) **数据对接层**
   - 抽象 `api.ts` 调用 FastAPI
   - 首页自动拉取：`/activity/today` `/calendar/today` `/todo/completed`

4) **视觉细化**
   - HIG 细节（卡片层级、栅格、字体层级）
   - 悬浮窗纸感纹理 + 手绘描边

## 下一步计划（后端能力）
1) 增加 `/assistant/command`（解析输入并返回预览）
2) 把 `review` 的模板输出与 PRD 内容完全对齐
3) 若需要日程/任务写入，补充 API：`/calendar/add` `/todo/add` 等

## 运行方式
- 启动 Tauri：
  - `cd src-tauri && cargo tauri dev`
- UI dev server：由 Tauri 自动执行 `cd src-ui && npm run dev`
- FastAPI：由 Tauri 自动拉起

---
更新时间：2026-01-26
