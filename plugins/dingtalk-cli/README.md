# 钉钉 CLI 插件

使用本机 `dws` CLI 完成日常办公操作。插件提供 `dingtalk-cli-setup`（安装/认证检查）和 `dingtalk-cli-use`（按实时帮助执行业务命令）两个 Skill。

## 使用

1. 在客户端添加[插件市场](https://github.com/partme-ai/full-work-plugins.git)，从该市场安装 `dingtalk-cli`。
2. 调用 `dingtalk-cli-setup` 检查本机 CLI 与身份；确需安装或登录时按 Skill 引导操作。
3. 调用 `dingtalk-cli-use`，先发现当前 CLI 的命令/schema，再执行目标任务。

安装插件包时不会自动安装 CLI；运行 setup Skill 后，若本机缺少 CLI，可在用户授权后按上游方式安装并验证。插件不打包 CLI 二进制或账号凭证，也不证明已完成真实 SaaS/云端调用。远端写操作按 Skill 要求先展示目标和变更并获得确认。

## 来源

本插件的工作流改写自 [ZCode `dingtalk-cli` 插件](https://github.com/zai-org/zcode-plugins/tree/0cc58d6/plugins/dingtalk-cli)；实际命令由[厂商 CLI](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli)提供。具体版本、作者和许可见 [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)。

## 版本与更新

当前源码版 `0.1.6` 对齐 [ZCode 0.1.1](https://github.com/zai-org/zcode-plugins/tree/35fbf90512809331040e83ea07952b183cb78f8a/plugins/dingtalk-cli)，提交与目录记录在 `zcode.lock.json`。Codex、ZCode、Kimi、Claude Code、Antigravity、Cursor、CodeBuddy、TRAE、Gemini CLI 和 DeepSeek Harness 共用本仓技能。更新后请从[插件市场](https://github.com/partme-ai/full-work-plugins.git)同步 `dingtalk-cli` 并新建会话，确认客户端加载的版本。
