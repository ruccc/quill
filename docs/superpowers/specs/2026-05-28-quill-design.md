# quill — 终端 Markdown 笔记工具

> Spec-Driven, Subagent-Built, Human-Owned.

---

## 1. 问题陈述

**quill** 是一个终端 Markdown 笔记工具，解决的是"开发者在终端中工作时需要快速记录、查找和管理笔记，但不想切换到 GUI 应用"的问题。

**目标用户**：习惯终端的开发者与技术写作者。

**为什么值得做**：
- 开发者 70% 的工作时间在终端中，切换到 GUI 笔记应用打断心流
- 现有 CLI 笔记工具（如 `tnote`、`nb`）要么功能单一，要么依赖复杂
- 笔记以纯文本 Markdown 存储，不锁定在专有格式，与 Obsidian/VS Code 等工具生态兼容

---

## 2. 用户故事

| 编号 | 角色 | 故事 | 优先级 |
|------|------|------|--------|
| US-1 | 开发者 | 作为一名开发者，我想在终端中用一条命令创建一篇新笔记，以便快速记录灵感而不打断工作流 | P0 |
| US-2 | 知识管理者 | 作为一名知识管理者，我想列出所有笔记并按标签筛选，以便快速找到相关主题的资料 | P0 |
| US-3 | 技术写作者 | 作为一名技术写作者，我想在终端中预览 Markdown 笔记的渲染效果，以便确认格式正确 | P0 |
| US-4 | 版本控 | 作为一名版本控，我想让笔记自动通过 Git 进行版本管理，以便回溯历史修改 | P1 |
| US-5 | 内容创作者 | 作为一名内容创作者，我想把我的笔记导出为 HTML，以便分享给他人或发布到博客 | P1 |
| US-6 | 笔记重度用户 | 作为一名笔记重度用户，我想用标签组织笔记，以便跨目录地按主题检索 | P0 |

---

## 3. 功能规约

### 模块 1：笔记 CRUD

#### `quill new <title> [options]`
- **输入**：`<title>`（必填，字符串），`-t/--tags`（可选，逗号分隔标签列表）
- **行为**：
  1. 将 title 转为 kebab-case slug
  2. 在笔记目录创建 `YYYY-MM-DD-<slug>.md` 文件
  3. 写入 YAML front matter（title、date、tags）和一个空内容模板
  4. 若文件名冲突，自动追加数字后缀（如 `-2`）
- **输出**：打印 `Created: /path/to/note.md`
- **错误处理**：笔记目录不存在时提示用户先 `quill init`

#### `quill list [options]`
- **输入**：`-t/--tags`（可选，多标签用逗号分隔，取交集），`--no-truncate`（不截断标题）
- **行为**：扫描笔记目录下所有 `.md` 文件，解析 front matter，按日期降序排列
- **输出**：表格（序号、标题、标签、日期），通过管道可被其他命令解析
- **边界**：无笔记时输出提示信息

#### `quill show <name> [options]`
- **输入**：`<name>`（笔记名，支持模糊前缀匹配或完整路径），`--raw/-r`（显示原始 Markdown）
- **行为**：
  1. 查找匹配的笔记文件
  2. 若匹配多个，列出候选让用户选择
  3. 默认用 rich.markdown 渲染后输出
  4. `--raw` 时输出原始文本（跳过 front matter 渲染但保留内容）
- **输出**：渲染后的 Markdown 或原始文本
- **错误处理**：无匹配时提示"笔记不存在"

#### `quill edit <name>`
- **输入**：`<name>`（笔记名/路径）
- **行为**：
  1. 查找笔记文件（同 show）
  2. 用 `$EDITOR` 环境变量指定的编辑器打开
  3. 若 `$EDITOR` 未设置，Linux/macOS 用 `vi`，Windows 用 `notepad`
  4. 等待编辑器退出后打印 `Saved`
- **错误处理**：无匹配时提示

#### `quill rm <name> [options]`
- **输入**：`<name>`，`--force`（跳过确认）
- **行为**：
  1. 查找笔记文件
  2. 默认交互确认是否删除
  3. 将文件移动到 `.trash/` 目录（非永久删除）
  4. `--force` 跳过确认直接删除
- **错误处理**：无匹配时提示

### 模块 2：标签系统

- **存储**：笔记 front matter 中 `tags: [tag1, tag2]`
- **筛选**：`quill list -t python,cli` 返回同时包含 python 和 cli 标签的笔记（交集）
- **管理**：`quill tags` 展示所有标签及其使用频次统计
- **边界**：无标签的笔记在 list 中标签列显示 `-`；标签名大小写敏感

### 模块 3：Markdown 终端渲染

- **引擎**：使用 `rich.markdown.Markdown` 渲染
- **支持元素**：ATX 标题（`#` ~ `######`）、无序/有序列表、围栏代码块、行内代码、粗体/斜体、链接、表格、块引用、水平分割线
- **回退**：对 rich 不支持的元素，回退显示原始文本
- **性能**：单文件超过 500 行时打印警告

### 模块 4：Git 集成

#### `quill init [--git]`
- **行为**：
  1. 创建笔记目录（若不存在）
  2. 创建 `.quill/config.toml` 配置文件
  3. 若 `--git` 指定或 git 已安装，在笔记目录初始化 Git 仓库
  4. 创建 `.gitignore` 忽略 `.trash/` 目录
  5. 创建初始 commit

#### `quill commit -m <message>`
- **行为**：在笔记目录执行 `git add -A && git commit -m "<message>"`
- **错误处理**：未初始化 Git 时提示

#### `quill log [options]`
- **行为**：运行 `git log` 展示提交历史
- **输入**：`--oneline`（简洁模式），`-n <num>`（限制条数）
- **错误处理**：未初始化 Git 时提示

#### 自动提醒
- `new`、`edit`、`rm` 操作后检查笔记目录是否为 Git 仓库，若有未提交更改则提示"你有未提交的更改，运行 `quill commit` 提交"

### 模块 5：导出功能

#### `quill export <name> --format <fmt> [options]`
- **输入**：`<name>`（笔记名/路径），`--format`（当前仅支持 `html`），`--output/-o`（输出路径，默认标准输出），`--all`（导出全部笔记到目录）
- **行为**：
  1. 使用 `mistune` 将 Markdown 转换为 HTML
  2. 用内嵌 CSS 模板包装，生成可读的 HTML 文件
  3. `--all` 时导出全部笔记，生成索引页
- **输出**：HTML 文件
- **错误处理**：不支持的格式提示错误

---

## 4. 非功能性需求

| 类别 | 要求 |
|------|------|
| 性能 | 列表展示 < 500ms（1000 篇以内）；单篇笔记查看 < 200ms |
| 可用性 | `--help` 提供完整命令文档；错误信息包含正确用法提示 |
| 兼容性 | 纯 Markdown 文件，与 Obsidian/VS Code 等工具兼容 |
| 可观测性 | `--verbose` 输出调试日志；`quill version` 查看版本 |
| 安全性 | 不读取笔记目录外的文件；Git 操作不破坏已有仓库 |
| 可移植性 | 支持 Linux、macOS、Windows；文件路径使用 pathlib |

---

## 5. 系统架构

```
                    ┌─────────────────────┐
                    │       CLI 层        │
                    │   click (cli.py)    │
                    │ 参数解析 / 输出格式化 │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │     核心逻辑层       │
                    │    core (core.py)   │
                    │ 笔记 CRUD / 标签 / 路径 │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
    ┌─────────▼────────┐ ┌────▼─────┐ ┌───────▼───────┐
    │    渲染引擎       │ │ Git 引擎  │ │   存储层       │
    │ render.py        │ │ git.py   │ │ (文件系统)      │
    │ rich + mistune   │ │subprocess│ │ pathlib        │
    └──────────────────┘ └──────────┘ └───────────────┘
```

### 组件说明

| 组件 | 文件 | 职责 |
|------|------|------|
| CLI 层 | `quill/cli.py` | click 命令定义、参数校验、输出格式化 |
| 核心逻辑 | `quill/core.py` | 笔记 CRUD 操作、front matter 解析、标签处理、路径管理 |
| 渲染引擎 | `quill/render.py` | Markdown → 终端渲染 (rich)，Markdown → HTML (mistune) |
| Git 引擎 | `quill/git.py` | Git init/commit/log 操作封装 |
| 配置 | `quill/config.py` | TOML 配置读写 |
| 工具函数 | `quill/utils.py` | slug 生成、文件名匹配、编辑器打开 |

### 数据流（以 `quill show my-note` 为例）

```
cli.py 解析参数 → core.py 查找文件 → 存储层读取 .md → core.py 解析 front matter
→ render.py 渲染 Markdown → cli.py 输出到终端
```

---

## 6. 数据模型

### 笔记文件格式

```markdown
---
title: 我的笔记
date: 2026-05-28
tags: [python, cli]
---

# 笔记内容

正文 Markdown 文本...
```

### 文件命名

```
YYYY-MM-DD-<kebab-case-title>.md
```

### 目录结构

```
~/notes/                     (用户指定的笔记目录)
├── 2026-05-28-my-note.md
├── 2026-05-27-python-tips.md
├── .quill/
│   ├── config.toml
│   └── .gitignore
└── .trash/                  (回收站)
```

### 配置模型 (`config.toml`)

```toml
notes_dir = "~/notes"
editor = "vim"
```

### 笔记数据模型（内部表示）

```python
@dataclass
class Note:
    path: Path
    title: str
    date: date
    tags: list[str]
    body: str  # front matter 之后的内容
```

---

## 7. 技术选型

| 组件 | 选择 | 理由 |
|------|------|------|
| 语言 | Python 3.11+ | 跨平台、生态丰富、CLI 快速开发 |
| CLI 框架 | click 8.x | 稳定成熟，子命令自动 help，社区标准 |
| Markdown 终端渲染 | rich 13.x | 原生 Markdown 语法高亮，无需额外依赖 |
| HTML 导出 | mistune 3.x | 快速 Markdown→HTML，支持自定义渲染器 |
| Git 操作 | subprocess | 零额外依赖，跨平台兼容 |
| 配置格式 | tomllib (stdlib) | Python 3.11+ 内置 TOML 解析 |
| 测试 | pytest 8.x | 生态系统最丰富 |
| Lint | ruff | 极快，替代 flake8/isort/black |
| 类型检查 | mypy | 渐进式类型检查 |

**前端豁免声明**：本项目为纯 CLI 工具，无前端界面。根据项目要求 §4.2(8)，免除 Open Design 设计系统要求。

---

## 8. API 设计（CLI 命令接口）

| 命令 | 子命令 | 参数 | 描述 |
|------|--------|------|------|
| `quill` | `init` | `--git/--no-git` | 初始化笔记目录 |
| | `new` | `<title>`, `-t/--tags` | 创建笔记 |
| | `list` | `-t/--tags`, `--no-truncate` | 列出笔记 |
| | `show` | `<name>`, `--raw/-r` | 查看笔记 |
| | `edit` | `<name>` | 编辑笔记 |
| | `rm` | `<name>`, `--force` | 删除笔记 |
| | `tags` | | 列出标签 |
| | `commit` | `-m <msg>` | Git 提交 |
| | `log` | `--oneline`, `-n <N>` | 查看历史 |
| | `export` | `<name>`, `--format`, `--output`, `--all` | 导出笔记 |
| | `version` | | 显示版本 |

---

## 9. 验收标准

| 模块 | 验收条件 |
|------|----------|
| CRUD | `quill new` → `quill list` → `quill show` → `quill edit` → `quill rm` 全流程可完成 |
| 标签 | 创建带标签笔记，`list -t` 正确筛选，`tags` 显示统计 |
| 渲染 | `show` 正确渲染代码块、标题、列表、链接、表格 |
| Git | `init --git` 创建仓库，`commit` 提交，`log` 显示历史 |
| 导出 | `export --format html` 输出可读 HTML |
| 测试 | pytest 覆盖率 >= 80% |
| Docker | `docker build` + `docker run` 完成构建与运行 |

---

## 10. 风险与未决问题

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| rich 渲染超大文件性能差 | 用户体验下降 | 超过 500 行时打印警告，支持 `--raw` 回退 |
| Windows 兼容性问题 | 跨平台不可用 | 全程使用 pathlib，编辑器 fallback 到 notepad |
| Git 自动操作与用户手动操作冲突 | 数据丢失 | 操作前检查仓库状态，不执行破坏性操作 |
| 模糊文件名前缀匹配歧义 | 匹配到错误笔记 | 多匹配时列出候选让用户选择 |

### 未决问题

- 是否支持 `quill new --stdin` 从管道输入内容？（留待后续迭代）
- 是否需要 `quill mv` 重命名命令？（当前通过编辑 front matter title 实现）
- HTML 导出模板是否需要用户自定义？（第一期用内嵌模板，后续迭代考虑）

---

*Spec 版本: v1.0*
*日期: 2026-05-28*
