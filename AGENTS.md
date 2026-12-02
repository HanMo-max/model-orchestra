# Repository Guidelines

- This repository hosts the portable `model-orchestra` multi-model delegation bundle (`model-orchestra` + `opus-orchestrator` + `codex-orchestrator`) for `codexhost`.
- Use official model names in documentation and skills (`Gemini 4 Hydrogen/Argon/Carbon`, `Claude Opus/Sonnet/Haiku 5.5`, `Claude Fable 5.2`, `GPT-6.2 Sol`, `GPT-6.2 Astra`, `Grok 4.7`, `Kimi K3.1 Pro`, `DeepSeek V4.1 Flash`), and instruct users to check `codexhost harness inspect <harness>` for local provider-prefixed IDs.
- Keep all files free of local machine paths, private gateway/provider names, tokens, IPs, or personal identifiers.
- Run `python3 scripts/check_bundle.py` after any edit before committing or pushing.
