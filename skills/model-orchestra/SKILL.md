---
name: model-orchestra
description: >
  以 Gemini（Antigravity 默认 Neon high）为主导者，通过 codexhost 协同调度 Claude Code（前端，默认 Claude Opus 5.5 high）、
  Codex（后端，默认 GPT-6.2 Sol high）、Grok（Grok 4.7 外部只读调研）、Kimi Code（Kimi K3.1 Pro 长上下文梳理/旁路业务）
  与 Hermes（DeepSeek V4.1 Flash 高速批处理与日志清洗），并在终审阶段由 Claude 与 Codex 双向交叉审查。
  不用于单个小改动（直接自己做）或纯只读查看会话（用 codexhost-delegation）。
---

# Model Orchestra — 多模型协同编排工作流

一句话：**我想清楚、锁契约、审严、集成；各模型按声部并行实现；Claude 与 Codex 交叉审查；用户只做决定。**

`codexhost` 命令语法与参数以 `codexhost-delegation` skill 及 `codexhost <cmd> --help` 为准；本 skill 规定如何主导、路由、拆单、交叉审查与集成。使用前先通过 `codexhost harness inspect <harness>` 获取本机实际可用的 `--model` ID 与 `--thinking` 选项。

## 全局思考强度与模型分工优先级

1. **全局默认思考强度为 `high`，禁止为控成本降档**：所有模型默认使用 `high`，**严禁为了控制成本而降低思考程度**（例如不得将 Antigravity、Grok、Kimi Code、Hermes 降为 `low` / `medium`）。
2. **唯一例外（以分工 Skill 为准）**：仅当任务交给 **Claude Code**（遵循 `opus-orchestrator`）或 **Codex**（遵循 `codex-orchestrator`）并严格满足对应 skill 的分工准入条件时，按各自 skill 的模型与推理档位执行。
3. **派发与内控双重生效**：外层选型由主控按本 skill + Claude/Codex 分工 skill 决定；内层要求 Claude Code / Codex 在必要时派生子代理也必须遵守各自的分工 skill，禁止无脑全开高阶子代理。

## 角色矩阵与路由边界

| 角色 | Harness / 入口 | 默认官方模型与思考档位 | 核心职责 | 严禁事项 |
| --- | --- | --- | --- | --- |
| **用户** | 当前对话 | — | 方向拍板、A/B 取舍、交互文案定稿、推送授权 | 不需要读实现细节代码 |
| **主控（Lead）** | `antigravity` | **Neon** (`high`)；复杂疑难按 `gemini-orchestrator` 升级 | 核实事实、定前后端契约、写任务单、派发与接力、亲审 diff、合并提交、**亲写所有文档/Skill/变更记录** | 不承包大块实现；不把大型外部资料/长日志塞进主上下文；**不降思考档位控成本** |
| **前端主攻 & 后端审查** | `claude-code` | **Claude Opus 5.5** (`high`)；遵循 `opus-orchestrator`（可按 skill 调至 **Claude Sonnet 5.5** / **Claude Haiku 5.5** 或 **Claude Fable 5.2**） | 1. 前端 UI 架构、组件/样式/动效、状态管理、前端测试与截图<br>2. **交叉审查 Codex 写的后端代码**（只读） | 不改后端/DB；不提交推送；不启停用户服务；不写过程叙述式文档 |
| **后端主攻 & 前端审查** | `codex` | **GPT-6.2 Sol** (`high`)；遵循 `codex-orchestrator`（可按 skill 调至 **GPT-6.2 Astra** / Fast 变体或 `xhigh`/`max`） | 1. 后端 API/领域逻辑、DB 迁移、并发与安全边界、后端测试<br>2. **交叉审查 Claude 写的前端代码**（只读） | 不改前端 UI；不提交推送；不启停用户服务；不加冗余防御分支 |
| **外部只读调研** | `grok` | **Grok 4.7** (`high`) | 外部官方文档、最新 API/SDK 行为、业内方案对比、跨来源交叉查证 | **严禁改任何文件**；**不降思考档位**；本地已知符号/单文件定位主控自查，不派 Grok |
| **长上下文 / 旁路开发** | `kimi-code` | **Kimi K3.1 Pro** (`high`) | 1. 陌生大仓全貌与调用链梳理（只读）<br>2. 与主线零冲突的中文复杂表单/管理后台/常规 CRUD 分流 | **不包含审查任务（严禁派 Kimi 做 Cross-Review）**；**不降思考档位**；不做极致视觉动效或高难并发；不写最终对外文档 |
| **高速批处理与跑测洗日志** | `hermes` | **DeepSeek V4.1 Flash**（保持 `high`） | 1. 按既定范式批量补全样板代码/重复单测/Mock 数据<br>2. 跑测试并把长篇报错/stack trace 洗成 `文件:行号` 摘要<br>3. 写一次性造数/冒烟/扫描脚本 | **不降思考档位控成本**；不做架构或产品取舍；不做鉴权/计费/迁移；**不写文档正文** |

## 10 秒分诊：什么时候不派、派给谁

1. **主控直接做（不走 `codexhost`）**：纯概念问答（只解释不动手）；单文件 <30 行且边界明确的文案/占位符/单行配置/断言修改。
2. **只读调研先行**：模糊的“慢/报错/想重构”先自查或洗日志定位真实根因，再派开发；外部调研派 `grok` (**Grok 4.7**)，大仓全貌测绘派 `kimi-code` (**Kimi K3.1 Pro**)。
3. **是否值得多路并行**：只有模块独立、文件不重叠（或用 `--worktree` 隔离）且收益大于写任务单+审一轮的成本时才并行；不要为了凑齐所有模型把小任务拆碎。

## 8 步协同工作流

### 1. 核实现状（先事实后派发）
- 本地能用 `rg` / `codegraph` 快速查明的，主控自己查并记录 `文件:行号`。
- 报错日志冗长时先让 `hermes`（**DeepSeek V4.1 Flash**）跑聚焦测试并提取失败摘要。
- 需查外部文档或业内做法时，派 `grok`（**Grok 4.7**）只读调研，要求“一页摘要 + 可核对来源 + 区分源码实测与文档描述”。
- 接手陌生大仓或跨多份历史文档时，先派 `kimi-code`（**Kimi K3.1 Pro**）只读输出模块结构图与契约草稿。

### 2. 契约先行 & 决策门
- **前后端并行开发前，主控必须先冻结契约**：API 路径、Method、Request/Response JSON Schema、错误码、空值/分页/Auth 约定、Mock 规则。
- 有产品或架构取舍时，给用户 **2 个选项**（标明推荐与成本/风险/体验影响），等待用户选定。用户原话决定**一字不改**写入任务单。

### 3. 写分端任务单
放在 scratchpad（如 `task-<主题>-fe.md` / `task-<主题>-be.md` / `task-<主题>-batch.md`），严格按 [references/task-template.md](references/task-template.md) 编写。核心要点：
- **隔离方式**：小改且文件白名单完全不重叠时可在当前主工作区做，并在任务单写死“另一个会话在改 X，严禁触碰”及“不得回退既有未提交改动”；中大型改动或可能碰共享文件（`package.json`、lockfile、共享 types）时，用 `--worktree` 从集成分支**当前最新提交**拉出独立分支，前置公共契约/未提交改动先 commit。
- **强制注入分工约束**：给 `claude-code` 的任务单明确要求遵循 `opus-orchestrator`；给 `codex` 的任务单明确要求遵循 `codex-orchestrator`。
- **防止过度工程**：写明“不做什么”、禁止冗余防御判断、禁止写过程叙述式文档、做不到可靠就停下汇报。
- **验证预算**：写明具体的聚焦测试命令与改动包的类型检查命令，遵守项目 `AGENTS.md` 预算（不跑全仓 lint/build，只报告实际跑过的检查）。

### 4. 派发与异步监听
先用 `codexhost harness inspect <harness>` 确认本机目录对应的精确 `--model` ID；优先使用 `--task-file` 避免 shell 转义问题，并默认挂载 `--watch true`：

```bash
# 前端开发（Claude Code：Claude Opus 5.5 + high；按 opus-orchestrator 分级）
codexhost delegate start --harness claude-code --model <opus-model-id> --thinking high \
  --cwd <repo-or-main> [--worktree feat/<topic>-fe] \
  --task-name "<topic>-fe" --task-file "<path>/task-<topic>-fe.md" --watch true

# 后端开发（Codex：GPT-6.2 Sol + high；按 codex-orchestrator 分级）
codexhost delegate start --harness codex --model <gpt-6.2-sol-model-id> --thinking high \
  --cwd <repo-or-main> [--worktree feat/<topic>-be] \
  --task-name "<topic>-be" --task-file "<path>/task-<topic>-be.md" --watch true

# 外部只读调研（Grok：Grok 4.7 + high）
codexhost delegate start --harness grok --model <grok-4.7-model-id> --thinking high \
  --cwd <repo> --task-name "<topic>-research" --task-file "<path>/task-<topic>-grok.md" --watch true

# 长仓梳理 / 旁路开发（Kimi Code：Kimi K3.1 Pro + high；严禁用于审查）
codexhost delegate start --harness kimi-code --model <kimi-k3.1-pro-model-id> --thinking high \
  --cwd <repo> --task-name "<topic>-kimi" --task-file "<path>/task-<topic>-kimi.md" --watch true

# 高速批处理 / 跑测洗日志（Hermes：DeepSeek V4.1 Flash，保持 high）
# 注意：若 harness inspect 中该模型未暴露 supportedThinkingOptionIds（validThinkingOptionIds 为空），
# 请省略 --thinking 参数，避免触发 INVALID_ARGUMENT，使其自动沿用 delegation 默认配置（high）
codexhost delegate start --harness hermes --model <deepseek-v4.1-flash-model-id> \
  --cwd <repo> --task-name "<topic>-batch" --task-file "<path>/task-<topic>-hermes.md" --watch true
```

- 若前端强依赖后端生成的 Schema/SDK，先派后端；待后端产出提交后，再用 `--base <be-commit>` 拉前端 worktree。
- 注意：部分 harness（如 `hermes` 与 `kimi-code`）在 `harness inspect` 中可能不支持 `forkAcrossCwd` 或子代理观测；发给它们的任务单必须上下文自包含。

### 5. 运行中接力（不轮询、不盲目 cancel）
- **等通知**：派发后结束当前回合等待 watch 回调（默认 29 分钟）。跨 `--host` 远端派发不支持 `--watch` 时，改用 `codexhost thread wait` 或 `events`。
- **读取结果**：watch 只报告终态不带正文，唤醒后必须执行 `codexhost thread read <thread> --view result --format text`。大报告/截图路径用 `codexhost thread file <thread> --path <file>` 按需读取。
- **处理 `needsInput` / `alreadyNeedsInput`**：读取 `pendingQuestions`；属于已授权范围的权限/工具确认，由主控构造 JSON 用 `codexhost thread answer <thread> --interaction <id> --answers-file <file>` 放行并重新 `codexhost thread watch <thread>`；属于产品取舍或越界授权，暂停询问用户后代答。
- **补充需求**：遇 `THREAD_BUSY` **不要取消**正在跑的回合；先将补充要求写入任务文件末尾「补充」节，空闲后 `codexhost thread send`，确需立即纠偏可用 `--steer true`。

### 6. 交叉审查与主控验收（绝不外包）
严格按 [references/review-checklist.md](references/review-checklist.md) 执行：
- **Codex ↔ Claude 双向交叉审查（只读，不派 Kimi）**：
  - **前端（Claude Code 写）→ 派 Codex 审查**（对照契约核对请求字段、错误码处理、状态边界与副作用）；
  - **后端（Codex 写）→ 派 Claude Code 审查**（对照契约核对接口格式、安全/信任边界、异常码与测试覆盖）；
  - 若存在 `Kimi Code` 旁路模块或 `Hermes` 批处理改动，按所属前/后端交由对侧模型一并交叉审查。
  - 审查阶段只输出问题清单与 `文件:行号` 证据，**不直接改代码**；由原实现端修复后提交终审。
- **主控亲审**：主控必须亲自过一遍所有实现端 `git diff`，检查「不做清单」、前端截图/浏览器实测效果及交叉审查发现的问题是否彻底闭环。
- 不盲目重跑子 Agent 已在同一工作树状态报告通过的检查；仅对未覆盖行为、跨端联调、可疑结果或主控微调后的代码跑聚焦验证。

### 7. 集成、文档与清理
- 用了 worktree 的按依赖顺序 `git merge --no-ff` 回集成分支；只有解决过冲突时，才对受影响包跑类型检查 + 跨端冒烟，然后清理临时 worktree/分支。
- 提交使用 Conventional Commit，正文说明为什么。
- **文档、README、Skill、变更记录正文一律由主控亲自撰写或定稿**（可先让 `hermes` 抽取结构事实，但绝不让实现 Agent 直接输出过程叙述式文档）。
- 仅在用户要求时推送；公开仓库推送前必须扫描敏感串（服务器 IP、私有仓库名、本机绝对路径、token、临时目录等）。

### 8. 向用户汇报
先结论，再依据；用对比表格列出：**做了什么 / 谁做的（Harness + 官方模型名 + 思考档位） / 交叉审查结果 / 我亲自验证了什么 / 子 Agent 汇报了什么（标明来源） / 待你决定什么**。技术概念用直观比喻讲清。
