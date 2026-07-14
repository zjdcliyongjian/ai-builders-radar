# AI Builders Radar 中文说明

AI Builders Radar 是一个 Codex Skill，用来追踪真正发布产品、模型、论文、代码和工程经验的 AI 建造者。它优先使用一手来源，过滤搬运、情绪和流量噪声，生成中文 AI 建造者日报，并按配置交付到飞书文档。

## 适合什么场景

- 每天追踪 AI 实验室、模型公司、工程团队和产品团队的新动态。
- 跟踪高信号 AI builders 的公开 X 帖子。
- 从媒体、播客和分析文章中发现线索，再回到一手来源核实。
- 为 AI 自媒体、选题、报告、视频脚本和内部研究提供素材。
- 把每日筛选结果沉淀为飞书文档，方便复盘和复用。

## 核心原则

- 跟踪建造者，不跟踪情绪型影响力。
- 产品、模型、API、论文、融资、组织变化等关键事实必须尽量回到一手来源。
- 媒体来源主要用于发现，不直接当作最终证据。
- 不为了凑数量而加入低价值条目。
- 明确区分事实、推断和待验证信息。

## 目录结构

```text
.
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── builder-policy.md
│   ├── digest-format.md
│   ├── feishu-delivery.md
│   └── sources.json
└── scripts/
    ├── source_manifest.py
    └── state_store.py
```

## 重要文件

- `SKILL.md`：Skill 的主说明，定义每日工作流、运行状态、飞书交付和来源变更规则。
- `references/sources.json`：官方来源、builders、媒体来源和 podcast 清单。
- `references/builder-policy.md`：候选条目的筛选和打分标准。
- `references/digest-format.md`：中文日报的结构和写作风格。
- `references/feishu-delivery.md`：飞书文件夹、文档和通知的创建规则。
- `scripts/source_manifest.py`：来源清单校验工具。
- `scripts/state_store.py`：URL 去重和运行状态提交工具。

## 运行态位置

可变状态不要写进 Skill 目录，也不要提交到 GitHub。默认放在：

```text
%USERPROFILE%\.codex\ai-builders-radar\
```

典型文件包括：

- `config.json`：时区、日程、飞书 token 和用户偏好。
- `state.json`：上次成功运行时间，以及已交付 URL 的 hash。
- `runs\YYYY-MM-DD.json`：每天选中的条目和交付结果。

## 校验来源清单

修改 `references/sources.json` 后，运行：

```powershell
python scripts/source_manifest.py validate
```

校验内容包括 source id、URL、feed URL、权重、builder handle、优先级和 podcast URL。

## URL 去重

`state_store.py` 会先归一化 URL，再生成 hash：

- 移除常见追踪参数，例如 `utm_*`、`ref`、`source`、`gclid` 等。
- 把 `twitter.com`、`www.twitter.com`、`www.x.com` 统一视为 `x.com`。
- 对同一条 builder post 避免重复交付。

常用命令：

```powershell
python scripts/state_store.py status --state "$env:USERPROFILE\.codex\ai-builders-radar\state.json"
python scripts/state_store.py filter --state "$env:USERPROFILE\.codex\ai-builders-radar\state.json" --input candidates.json --output fresh.json
python scripts/state_store.py commit --state "$env:USERPROFILE\.codex\ai-builders-radar\state.json" --input delivered.json
```

## 飞书交付

创建或更新飞书资源前，先阅读 `references/feishu-delivery.md`。默认结构是：

```text
AI Builders Radar
├── 00｜关注名单与运行说明
├── 01｜每日简报
│   └── YYYY-MM
│       └── YYYY-MM-DD｜AI Builders Daily
├── 02｜每周趋势
└── 99｜运行状态
```

飞书 IM 通知默认不主动开启，只有用户明确批准后才发送文档链接。

## 安全注意事项

- 不要把飞书 token、授权输出、运行状态文件提交到仓库。
- 不要把 `%USERPROFILE%\.codex\ai-builders-radar\` 放进 Git。
- 生成日报时不要暴露原始授权信息。
- 对媒体独家或二手报道保留“待一手来源确认”的标记。

## 发布前检查清单

1. 运行 `python scripts/source_manifest.py validate`。
2. 检查 Python 脚本语法。
3. 确认没有提交 `config.json`、`state.json`、`runs/`、`.env` 或授权输出。
4. 检查 `references/sources.json` 是否有重复、过期或低信号来源。
5. 跑一次端到端样例，确认飞书文档能成功创建。
6. 再开启定时自动化。
