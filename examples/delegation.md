# 多模型协同示例：新增导出记录接口与前端弹窗

## 场景
需要为一个全栈项目新增“异步导出 CSV”功能，涉及未知历史导出模块、后端任务队列与前端下载状态轮询。

## 执行节奏

1. **只读探路（Kimi Code）**
   - 主控（Antigravity `Neon`，`high`）派 `kimi-code`（**Kimi K3.1 Pro**, `high`）通读现有 `exports/` 与前端 `modals/` 目录，输出带 `文件:行号` 的现状图。（Kimi 仅做全仓梳理与旁路开发，不承担审查。）
2. **外部核实（Grok，按需）**
   - 若涉及特定浏览器流式下载或 S3 签名头兼容性，派 `grok`（**Grok 4.7**, `high` 只读）查官方文档并附可点来源。
3. **主控锁定契约（Antigravity Neon）**
   - 冻结 `POST /api/exports` 与 `GET /api/exports/:id` 的 Request/Response Schema、错误码与轮询间隔，若有产品取舍给用户 2 个选项拍板。
4. **并行实现（Codex 后端 ∥ Claude 前端）**
   - 分别拉 `--worktree feat/export-be` 与 `--worktree feat/export-fe` 派发，并挂 `--watch true`。
   - 两端任务单原样贴入同一份契约、明确文件白名单与验证预算，并分别遵循 `codex-orchestrator` 与 `opus-orchestrator`。
5. **批量补测 / 洗日志（Hermes DeepSeek V4.1 Flash）**
   - 后端主逻辑定型后，把 10 组边界参数的表格驱动单测模板交给 `hermes`（保持 `high`）批量补全；若出现大段 CI 报错，先让 `hermes` 清洗成 `文件:行号` 摘要。
6. **Codex ↔ Claude 双向交叉审查与集成**
   - **前端（Claude 写）→ 派 Codex 只读审查**：核对请求字段、轮询竞态与错误态处理，返回 `文件:行号` 问题清单。
   - **后端（Codex 写）→ 派 Claude 只读审查**：核对接口契约、导出权限隔离、安全边界与测试有效性，返回 `文件:行号` 问题清单。
   - 原实现端修复后，主控亲自查看前端截图与全部 diff，按序 `merge --no-ff`、跑聚焦联调冒烟、亲写变更说明并向用户汇报。
