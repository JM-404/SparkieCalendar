# Claude Code Skills 完整指南

本文档介绍 Claude Code CLI 中所有可用的 skills 及其使用方法。

## 目录

- [文档处理类](#文档处理类)
- [创意设计类](#创意设计类)
- [内容提取类](#内容提取类)
- [开发工具类](#开发工具类)
- [笔记管理类](#笔记管理类)
- [沟通协作类](#沟通协作类)
- [使用方法](#使用方法)
- [Python 集成](#python-集成)

---

## 文档处理类

### docx

**功能**: 创建、编辑和分析 Word 文档，支持批注、修订追踪、格式保留

**适用场景**:
- 创建新的 Word 文档
- 修改现有文档内容
- 添加批注和评论
- 处理修订追踪（Track Changes）
- 保留文档格式

**调用方式**: `/docx`

**示例**:
```
"创建一个包含项目概述的 Word 文档"
"在这个 docx 文件中添加批注"
"提取这个 Word 文档的所有文本"
```

---

### pptx

**功能**: 创建、编辑和分析 PowerPoint 演示文稿，支持布局和备注

**适用场景**:
- 制作演示文稿
- 修改幻灯片内容
- 添加演讲者备注
- 处理幻灯片布局
- 批量处理演示文稿

**调用方式**: `/pptx`

**示例**:
```
"创建一个介绍产品的 PPT"
"在幻灯片中添加图表"
"提取演示文稿的所有文本内容"
```

---

### xlsx

**功能**: 处理 Excel 表格，支持公式、格式、数据分析和可视化

**适用场景**:
- 创建/分析表格数据
- 使用 Excel 公式
- 数据清洗和转换
- 创建图表和可视化
- 处理 CSV/TSV 文件

**调用方式**: `/xlsx`

**示例**:
```
"分析这个 Excel 文件中的销售数据"
"创建一个带公式的预算表"
"将 CSV 文件转换为格式化的 Excel 表格"
```

---

### pdf

**功能**: PDF 文档提取、创建、合并、拆分、表单填写

**适用场景**:
- 提取 PDF 中的文本和表格
- 合并多个 PDF 文件
- 拆分 PDF 页面
- 填写 PDF 表单
- 创建新的 PDF 文档

**调用方式**: `/pdf`

**示例**:
```
"提取这个 PDF 的所有文本"
"合并这三个 PDF 文件"
"填写这个 PDF 表单"
```

---

### doc-coauthoring

**功能**: 协作编写文档的结构化工作流程

**适用场景**:
- 编写技术文档
- 创建项目提案
- 撰写技术规范
- 编写决策文档
- 结构化内容创作

**调用方式**: `/doc-coauthoring`

**示例**:
```
"帮我写一份技术设计文档"
"创建一个项目提案"
"编写产品需求文档"
```

---

## 创意设计类

### canvas-design

**功能**: 创建美观的海报、艺术作品等静态视觉设计（PNG/PDF）

**适用场景**:
- 制作海报
- 创建设计图
- 生成视觉艺术
- 制作宣传材料

**调用方式**: `/canvas-design`

**示例**:
```
"创建一个科技主题的海报"
"设计一个活动邀请卡"
"制作一个产品宣传图"
```

---

### algorithmic-art

**功能**: 使用 p5.js 创建算法艺术、生成艺术、流场、粒子系统

**适用场景**:
- 生成艺术创作
- 算法可视化
- 交互式艺术
- 创意编程
- 流场和粒子效果

**调用方式**: `/algorithmic-art`

**示例**:
```
"创建一个粒子系统动画"
"生成一个流场艺术作品"
"制作一个算法艺术项目"
```

---

### frontend-design

**功能**: 创建高质量的前端界面，避免通用 AI 美学

**适用场景**:
- 构建网页和组件
- 创建落地页
- 制作仪表板
- 设计 React 组件
- HTML/CSS 布局

**调用方式**: `/frontend-design`

**示例**:
```
"创建一个现代化的落地页"
"设计一个用户仪表板"
"构建一个待办事项应用"
```

---

### slack-gif-creator

**功能**: 创建适配 Slack 的动画 GIF

**适用场景**:
- 为 Slack 制作动画表情
- 创建演示动画
- 制作团队表情包

**调用方式**: `/slack-gif-creator`

**示例**:
```
"创建一个庆祝的 GIF 表情"
"制作一个 Slack 动画"
```

---

### theme-factory

**功能**: 为各类文档应用主题样式（10种预设+自定义）

**适用场景**:
- 为幻灯片应用主题
- 统一文档风格
- 为网页应用样式
- 快速美化内容

**调用方式**: `/theme-factory`

**示例**:
```
"给这个演示文稿应用专业主题"
"为这个网页应用深色主题"
```

---

### brand-guidelines

**功能**: 应用 Anthropic 官方品牌色彩和字体

**适用场景**:
- 使用 Anthropic 品牌风格
- 应用官方设计规范
- 保持品牌一致性

**调用方式**: `/brand-guidelines`

**示例**:
```
"用 Anthropic 品牌风格创建文档"
"应用官方品牌颜色"
```

---

## 内容提取类

### article-extractor

**功能**: 从 URL 提取干净的文章内容，无广告和杂质

**适用场景**:
- 保存博客文章
- 提取在线教程
- 下载在线内容
- 清理网页内容

**调用方式**: `/article-extractor`

**示例**:
```
"从这个 URL 提取文章内容"
"保存这个博客文章为文本"
"下载这个教程的内容"
```

---

### youtube-transcript

**功能**: 下载 YouTube 视频字幕/转录文本

**适用场景**:
- 获取视频字幕
- 分析视频内容
- 提取演讲文本
- 学习视频内容

**调用方式**: `/youtube-transcript`

**示例**:
```
"下载这个 YouTube 视频的字幕"
"获取这个视频的转录文本"
```

---

### tapestry

**功能**: 统一内容提取和行动计划（自动识别内容类型）

**适用场景**:
- 从 URL 提取内容并制定计划
- 综合处理多种内容类型
- 将内容转化为行动步骤

**调用方式**: `/tapestry` 或 `tapestry <URL>`

**示例**:
```
"tapestry https://example.com/article"
"提取这个 URL 的内容并帮我制定学习计划"
```

---

### ship-learn-next

**功能**: 将学习内容转化为可执行的行动步骤

**适用场景**:
- 将教程转为实践任务
- 制定学习计划
- 创建学习任务清单
- 设计学习路径

**调用方式**: `/ship-learn-next`

**示例**:
```
"将这个 Python 教程转化为学习计划"
"为这个课程创建实践任务"
```

---

## 开发工具类

### web-artifacts-builder

**功能**: 创建复杂的多组件 Web artifacts（React, Tailwind, shadcn/ui）

**适用场景**:
- 构建复杂 Web 应用
- 创建多页面应用
- 使用 shadcn/ui 组件
- React 状态管理
- 路由和导航

**调用方式**: `/web-artifacts-builder`

**示例**:
```
"创建一个带路由的多页面应用"
"构建一个使用 shadcn/ui 的管理面板"
```

---

### webapp-testing

**功能**: 使用 Playwright 测试本地 Web 应用

**适用场景**:
- 测试前端功能
- 验证 UI 行为
- 捕获浏览器截图
- 查看浏览器日志
- 调试 Web 应用

**调用方式**: `/webapp-testing`

**示例**:
```
"测试 localhost:3000 的登录功能"
"截图这个网页的首页"
"验证表单提交是否正常工作"
```

---

### mcp-builder

**功能**: 创建高质量的 MCP（Model Context Protocol）服务器

**适用场景**:
- 为 LLM 构建外部服务集成
- 创建自定义工具
- 集成 API 服务
- 扩展 Claude 能力

**调用方式**: `/mcp-builder`

**示例**:
```
"创建一个天气 API 的 MCP 服务器"
"构建一个数据库查询 MCP 工具"
```

---

### skill-creator

**功能**: 创建和更新 skills

**适用场景**:
- 开发自定义 skill
- 扩展 Claude 能力
- 封装领域知识
- 创建工作流

**调用方式**: `/skill-creator`

**示例**:
```
"创建一个管理笔记的 skill"
"更新现有的 skill"
```

---

## 笔记管理类

### obsidian-vault-manager

**功能**: Obsidian 笔记增删改查、标签、双向链接管理

**适用场景**:
- 管理 Obsidian Vault
- 创建和编辑笔记
- 搜索笔记内容
- 管理标签和链接
- 组织笔记结构

**调用方式**: 自动触发（当提到 Obsidian 笔记管理时）

**示例**:
```
"在我的 Obsidian vault 中创建一个项目笔记"
"搜索所有带 #AI 标签的笔记"
"找到所有链接到这个笔记的其他笔记"
```

**特殊说明**: 这是为 `/Users/jm/Documents/Obsidian Vault` 专门创建的 skill，会自动整合其他 Obsidian 相关 skills。

---

### obsidian-markdown

**功能**: 创建和编辑 Obsidian 风格的 Markdown（wikilinks、callouts等）

**适用场景**:
- 处理 Obsidian .md 文件
- 使用 wikilinks
- 创建 callouts
- 嵌入内容
- Obsidian 特殊语法

**调用方式**: 自动触发（当处理 Obsidian markdown 时）

**示例**:
```
"创建一个带 callout 的 Obsidian 笔记"
"添加 wikilink 到其他笔记"
```

---

### json-canvas

**功能**: 创建和编辑 JSON Canvas 文件（思维导图、流程图）

**适用场景**:
- 在 Obsidian 中创建可视化画布
- 制作思维导图
- 绘制流程图
- 可视化知识结构

**调用方式**: 自动触发（当提到 canvas、思维导图时）

**示例**:
```
"创建一个项目规划的思维导图"
"制作一个流程图 canvas"
```

---

### obsidian-bases

**功能**: 创建和编辑 Obsidian Bases（数据库视图、过滤器、公式）

**适用场景**:
- 创建笔记的数据库视图
- 添加过滤器和公式
- 表格视图/卡片视图
- 数据聚合和统计

**调用方式**: 自动触发（当提到 base、数据库视图时）

**示例**:
```
"创建一个项目笔记的数据库视图"
"为笔记添加表格视图和过滤器"
```

---

## 沟通协作类

### internal-comms

**功能**: 编写内部沟通文档（状态报告、更新、FAQ、事故报告）

**适用场景**:
- 企业内部沟通
- 项目状态更新
- 编写 FAQ
- 事故报告
- 团队公告

**调用方式**: `/internal-comms`

**示例**:
```
"写一份项目状态更新"
"创建一个 FAQ 文档"
"编写一份事故报告"
```

---

## 使用方法

### 命令行调用

```bash
# 直接调用 skill
/docx

# 或在命令中提到相关关键词
"帮我创建一个 Word 文档"  # 自动触发 docx skill
```

### 自动触发

Claude Code 会根据你的请求内容自动识别并触发相应的 skill。例如：

- 提到 "PPT" 或 "演示文稿" → 触发 `pptx`
- 提到 "Obsidian 笔记" → 触发 `obsidian-vault-manager`
- 提到 "YouTube 字幕" → 触发 `youtube-transcript`
- 提到 "思维导图" → 触发 `json-canvas`

---

## Python 集成

### 方法 1: 使用 Claude Code CLI

```python
import subprocess
import json

def call_claude_skill(prompt, skill=None):
    """调用 Claude Code skill"""
    cmd = ["claude", "-p", prompt, "--output-format", "json"]

    result = subprocess.run(cmd, capture_output=True, text=True)
    return json.loads(result.stdout)

# 示例
response = call_claude_skill("在我的 Obsidian vault 中创建一个笔记")
print(response['result'])
```

### 方法 2: 使用 Claude Agent SDK

```python
import asyncio
from claude_agent_sdk import query

async def use_skill():
    async for message in query(
        prompt="创建一个项目规划的 PPT",
        options={"allowed_tools": ["Read", "Write", "Edit"]}
    ):
        print(message)

asyncio.run(use_skill())
```

### 方法 3: 使用 Claude API

```python
import anthropic

client = anthropic.Anthropic()
response = client.messages.create(
    model="claude-opus-4-5-20251101",
    max_tokens=4096,
    messages=[{
        "role": "user",
        "content": "帮我分析这个 Excel 文件的数据"
    }]
)
print(response.content[0].text)
```

---

## 按使用频率推荐

### 🔥 高频使用
- **docx** / **pptx** / **xlsx** - 日常办公必备
- **obsidian-vault-manager** - 笔记管理
- **pdf** - 文档处理
- **frontend-design** - Web 开发

### 💡 创意工作
- **canvas-design** - 设计海报/图片
- **algorithmic-art** - 创意编程
- **theme-factory** - 快速应用主题

### 📚 学习研究
- **article-extractor** - 保存在线内容
- **youtube-transcript** - 视频学习
- **ship-learn-next** - 学习计划
- **tapestry** - 综合内容处理

### 🛠️ 开发工具
- **mcp-builder** - 构建 MCP 服务器
- **skill-creator** - 创建自定义 skills
- **webapp-testing** - 测试 Web 应用
- **web-artifacts-builder** - 复杂 Web 应用

---

## 技巧和最佳实践

1. **明确描述任务**: 提供清晰的上下文和期望结果
2. **指定文件路径**: 在需要时提供完整的文件路径
3. **组合使用**: 可以在一个任务中使用多个 skills
4. **利用自动触发**: 使用关键词让 Claude 自动选择合适的 skill

---

## 更多资源

- [Claude Code 官方文档](https://github.com/anthropics/claude-code)
- [Claude API 文档](https://docs.anthropic.com)
- [MCP 协议文档](https://modelcontextprotocol.io)

---

*最后更新: 2026-01-27*
