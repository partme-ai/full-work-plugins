# DingTalk CLI plugin

This package supplies `dingtalk-cli-setup` and `dingtalk-cli-use` Skills for the locally installed vendor CLI. Install `dingtalk-cli` from the [marketplace](https://github.com/partme-ai/full-work-plugins.git), verify CLI access and identity, then discover commands using live help. Installing this plugin package does not automatically install the CLI. The setup Skill can install it using the upstream method after user authorization, then verify the result. The package does not bundle the CLI binary or credentials. Remote writes require an explicit target and user confirmation.

Workflow adapted from the [ZCode `dingtalk-cli` plugin](https://github.com/zai-org/zcode-plugins/tree/0cc58d6/plugins/dingtalk-cli); commands come from the [vendor CLI](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli). See [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

## Version and updates

Version `0.1.5` tracks [ZCode 0.1.1](https://github.com/zai-org/zcode-plugins/tree/35fbf90512809331040e83ea07952b183cb78f8a/plugins/dingtalk-cli). See `zcode.lock.json` for the source revision. Codex, ZCode, Kimi, Claude Code, Antigravity, Cursor, CodeBuddy, TRAE, Gemini CLI and DeepSeek Harness use the same skills. After updating `dingtalk-cli` via the [marketplace](https://github.com/partme-ai/full-work-plugins.git), start a fresh session and verify the version.
