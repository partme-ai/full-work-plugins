# WeCom CLI plugin

This package supplies `wecom-cli-setup` and `wecom-cli-use` Skills for the locally installed vendor CLI. Install this directory as a local Agent Plugin, run setup to verify CLI and identity, then use cli with live command discovery. Installing this plugin package does not automatically install the CLI. The setup Skill can install it using the upstream method after user authorization, then verify the result. The package does not bundle the CLI binary or credentials. Remote writes require an explicit target and user confirmation.

Workflow adapted from the [ZCode `wecom-cli` plugin](https://github.com/zai-org/zcode-plugins/tree/0cc58d6/plugins/wecom-cli); commands come from the [vendor CLI](https://github.com/WecomTeam/wecom-cli). See [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

## Local plugin package

Version `0.1.3` tracks [ZCode 0.1.1](https://github.com/zai-org/zcode-plugins/tree/35fbf90512809331040e83ea07952b183cb78f8a/plugins/wecom-cli). See `zcode.lock.json` for the source revision. Codex, ZCode, Kimi, Claude Code, Antigravity, Cursor, CodeBuddy, TRAE, Gemini CLI and DeepSeek Harness use the same skills. Test the local package separately from the published marketplace version.
