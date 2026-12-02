# 安装与使用说明

## 1. 前置依赖

1. 安装并启动 [CodexHost](https://github.com/HanMo-max/codex-host)，确认 `codexhost` CLI 在 `PATH` 中可用。
2. 检查已就绪的 Harness 与本机真实 Model ID（不同网关或订阅环境的精确 `--model` ID 以 `inspect` 输出为准）：

```bash
codexhost harness list
codexhost harness inspect claude-code
codexhost harness inspect codex
codexhost harness inspect grok
codexhost harness inspect kimi-code
codexhost harness inspect hermes
```

> 提示：如果某自定义模型（例如部分 `hermes` 模型）在 `codexhost harness inspect` 中未返回 `supportedThinkingOptionIds`，派发时不要强行传 `--thinking`（否则会报 `INVALID_ARGUMENT`），应通过 CodexHost 的 delegation 默认偏好或对应客户端配置文件保持 `high`（严禁为控成本降档）。

## 2. 按端安装本仓库打包的 3 个 Skill

建议**按职责分开安装**，避免子 Agent 重复加载主控编排文档：

```bash
# 1) 主控工作流 Skill -> Antigravity / Gemini 主控端（默认 Neon + high）
mkdir -p ~/.gemini/config/skills
cp -R skills/model-orchestra ~/.gemini/config/skills/model-orchestra

# 2) 前端模型分工 Skill -> Claude Code
mkdir -p ~/.claude/skills
cp -R skills/opus-orchestrator ~/.claude/skills/opus-orchestrator

# 3) 后端模型分工 Skill -> Codex
mkdir -p ~/.codex/skills
cp -R skills/codex-orchestrator ~/.codex/skills/codex-orchestrator
```

- 如需多客户端共享主控工作流，也可额外放到 `~/.agents/skills/model-orchestra`（注意检查各端 skill 命名冲突）。
- Antigravity 主控默认按 `Neon (high)` 运行，如需配置主控端升档策略，可配合 `gemini-orchestrator` 使用。

## 3. 安全边界提醒

- 公开仓库或跨端任务前，先确认你的 `codexhost` 权限模式与 `CODEXHOST_*` 环境变量设置（参考 `codexhost delegate --help`）。
- 遇到 `needsInput` 时由主控通过 `codexhost thread read` 读取 `pendingQuestions` 并判断是否可代答，涉及产品取舍或越权操作一律交还用户决定。
