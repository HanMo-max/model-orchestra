# Model Orchestra

**多模型协作交响编排工作流**：由主导 Agent（默认 **Gemini 4 Hydrogen**）负责核实事实、冻结前后端契约、拆写任务单、异步调度与亲审集成；让不同擅长方向的模型按声部各司其职，用户只做关键取舍。

本仓库打包了主控工作流 skill 与前后端配套的模型分工 skill（`model-orchestra` + `opus-orchestrator` + `codex-orchestrator`），基于 [CodexHost](https://github.com/HanMo-max/codex-host) 的跨 Harness 委派与 Thread 管理能力构建，可与同系列的 [Claude Task Crew](https://github.com/HanMo-max/claude-task-crew) 和 [ChatGPT Task Crew](https://github.com/HanMo-max/chatgpt-task-crew) 协同使用。

## 模型声部与分工矩阵

| 声部 / 角色 | Harness | 默认官方模型 | 默认思考档位 | 核心职责 | 严禁事项 |
| --- | --- | --- | --- | --- | --- |
| **指挥（Lead）** | `antigravity` | **Gemini 4 Hydrogen**（按 `gemini-orchestrator` 升 **Gemini 4 Argon** / **Gemini 4 Carbon**） | `high` | 核实事实、定前后端契约、拆任务单、异步接力、亲审 diff、合并提交、写文档正文 | 不承包大块实现；不吞海量原始日志 |
| **前端声部** | `claude-code` | **Claude Opus 5.5**（遵循 `opus-orchestrator`，可降 **Claude Sonnet 5.5** / **Claude Haiku 5.5** 或升 **Claude Fable 5.2**） | `high`（以 `opus-orchestrator` 为准） | UI 架构、交互状态、动效、响应式/可访问性、前端单测与截图 | 不改后端/DB；不提交推送；不写过程叙述文档 |
| **后端声部** | `codex` | **GPT-6.2 Sol**（遵循 `codex-orchestrator`，可用 **GPT-6.2 Astra** / Fast 变体或升 `xhigh`/`max`） | `high`（以 `codex-orchestrator` 为准） | API 与领域逻辑、DB 迁移、并发与安全边界、后端测试 | 不改前端 UI；不提交推送；不加冗余防御分支 |
| **外部情报** | `grok` | **Grok 4.7** | `high` | 官方文档、最新 API/SDK 变更、业内方案对比与来源核实 | **严禁改文件**；本地已知定位由主控自查 |
| **长仓侦察 / 旁路 / 审查** | `kimi-code` | **Kimi K3.1 Pro** | `high`（深度审查用 `max`） | 陌生大仓全貌测绘（只读）、无冲突中文业务模块分流、第三方中立 Cross-Review | 不替代主攻的高难度交互或底层并发 |
| **高速批处理与洗日志** | `hermes` | **DeepSeek V4.1 Flash** | 默认 `high`（机械活可降 `medium`/`low`） | 按既定范式补样板代码/测试/Mock、跑测提取失败摘要、造数与冒烟脚本 | 不做架构/安全/产品决策；**不写文档正文** |

> **全局默认思考强度规则**：所有模型默认思考强度为 `high`；当任务命中各自模型分工 Skill（`gemini-orchestrator`、`opus-orchestrator`、`codex-orchestrator`）并触发其中的升降级条件时，**以对应 Skill 为准**。

## 8 步闭环工作流

1. **分诊止损**：单文件小改或纯概念提问由主控直接完成，不走委派。
2. **先查事实**：本地用 `rg`/`codegraph` 定点查；长日志先让 `hermes`（DeepSeek V4.1 Flash）洗出摘要；外部资料派 `grok`（Grok 4.7）；陌生大仓派 `kimi-code`（Kimi K3.1 Pro）只读测绘。
3. **契约先行 & 决策门**：前后端并行前由主控冻结 API / Schema / 错误码契约；有 A/B 取舍时给用户 2 个选项并标推荐，原话写死进任务单。
4. **分端任务单**：按 `references/task-template.md` 写入共享契约、文件白名单、不做什么、项目红线、模型分工约束与验证预算。
5. **隔离派发**：主工作区严禁同文件双写，中大型改动或可能碰共享文件时用 `codexhost delegate start --worktree` 隔离，默认挂 `--watch true`。
6. **异步接力**：不轮询；唤醒后 `codexhost thread read` 读取结果；遇 `needsInput` 用 `thread answer` 代答既定权限或转问用户；遇 `THREAD_BUSY` 先写「补充」节再用 `--steer true` 或等闲后发送。
7. **不外包审查**：主控必读 diff，核对契约对齐与安全边界；高风险跨端联动可派 **Kimi K3.1 Pro**（`max`）只读做第三方 Cross-Review；必要时主控亲跑聚焦测试。
8. **集成与汇报**：`merge --no-ff` 回主分支、清理临时 worktree、由主控亲写文档与 commit；公开推送前扫描敏感串；按“做了什么 / 谁做的 / 我亲验 vs 子 Agent 汇报 / 待决策”汇报。

## 仓库内容

```text
skills/
  model-orchestra/                主控编排 Skill（适配 Gemini / 主控 Agent）
    SKILL.md
    references/
      task-template.md            分端任务单模板
      review-checklist.md         主控审查与集成检查清单
  opus-orchestrator/              前端 Claude Code 模型分工 Skill（Opus 5.5 / Sonnet 5.5 / Haiku 5.5 / Fable 5.2）
    SKILL.md
  codex-orchestrator/             后端 Codex 模型分工 Skill（GPT-6.2 Sol / GPT-6.2 Astra）
    SKILL.md
docs/
  installation.md                 分端安装、模型 ID 探测与验证说明
examples/
  delegation.md                   多模型协同完整示例
scripts/
  check_bundle.py                 无第三方依赖的静态检查与敏感词扫描
```

## 快速开始

1. 确认本机已安装并登录 [CodexHost](https://github.com/HanMo-max/codex-host)，且目标 Harness 在 `codexhost harness list` 中可用。
2. 按 [安装说明](docs/installation.md) 分别将三个 skill 安装到主控端、Claude Code 与 Codex 的 skill 目录。
3. 运行 `codexhost harness inspect <harness>` 确认你本地实际的 Model ID 与 `supportedThinkingOptionIds`。
4. 在主控会话中触发：

```text
使用 model-orchestra。先核实现状并锁定前后端契约，再按角色拆分任务单派发执行；
所有模型默认 high，命中 opus-orchestrator / codex-orchestrator 时以各自 skill 为准。
完成后由你亲自审 diff 并验收集成。
```
