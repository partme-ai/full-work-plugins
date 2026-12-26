# 本地源码包与多宿主验证

在完整工作区的 `full-work-plugins/` 目录运行。构建工具读取相邻的独立插件仓和 [ZCode 的已提交市场清单](https://github.com/zai-org/zcode-plugins/blob/35fbf90512809331040e83ea07952b183cb78f8a/marketplace.json)。它按插件 ID 匹配 `catalog.json` 中的正式插件和候选插件，忽略研究仓的未提交改动。

## 对齐范围

| 插件 | ZCode 基线 | 本次发布版 |
| --- | --- | --- |
| dingtalk-cli、wecom-cli | 0.1.1 | 0.1.3 |
| lark-cli | 0.1.2 | 0.1.3 |
| tencent-meeting-cli | 0.1.3 | 0.1.3 |
| cadcraft、deckcraft、designcraft、gridcraft、pdfcraft、photocraft、soundcraft、vectorcraft、wordcraft | 0.2.4 | 0.2.4-dev.20261227.1 |

每个插件仓的 `zcode.lock.json` 记录上游提交、目录树和版本。CLI 保留独立版本序列、账号检查和写操作确认。Craft 保留增强版编辑器和已有运行包的 SHA-256，插件版本与内置编辑器版本分别管理。EffectCraft、FigCraft、FilmCraft 和 LightCraft 在本次上游清单中没有同名条目。

本地构建优先读取 `../full-work-plugins-repositories/<插件名>-plugin/`，也兼容仍位于 `../full-aigc-plugins-repositories/` 的 Craft 检出。公开市场沿用 `catalog.json` 中固定的发布版本。源码变更尚未发布时，使用本地市场 `full-work-local`，避免引用尚不存在的标签。

## 构建与复测

需要 Git、Node.js 24 和 Python 3.9 或更高版本。每次构建指定一个新目录，已有目录不会被覆盖。

```sh
out="dist/source-$(git -C ../research/zcode-plugins rev-parse --short=7 HEAD)"
python3 scripts/build-source-marketplace.py "$out"
python3 scripts/verify-source-marketplace.py "$out"
```

构建时自动运行 `node --test scripts/tests/source-hosts.test.mjs`，核对上游版本、图标、宿主入口、技能清单及 DSH 加载。上游 HEAD 变化后，先审阅相关目录、市场字段和资源差异，再更新各仓的锁文件与实现。仅改提交号无法证明新行为兼容。

复测需要本机的 Codex、Claude Code、Antigravity、Gemini CLI 和 Qoder CLI，以及工作区的 portable 校验器和 ZCode 仓的 `scripts/validate.py`。脚本在临时 Codex 配置内登记本地市场，校验清单并逐个启动 MCP，核对版本、工具和面板资源。它不会安装插件、登录账号或调用业务接口。实际打开 Craft 时，首次启动可能需要联网获取固定运行包。

## 输出目录与入口

| 宿主 | 相对于输出目录的入口 | 验证范围 |
| --- | --- | --- |
| Codex | `.agents/plugins/marketplace.json` | 原生市场发现、插件版本、MCP |
| ZCode | `marketplace.json`、`plugins/<id>/.zcode-plugin/` | 上游校验器、面板资源与 MCP |
| [Kimi Code](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/plugins) | `kimi-marketplace.json` 或 `plugins/<id>/kimi.plugin.json` | 本地来源、技能目录及相对工作目录 |
| Claude Code、Qoder | `.claude-plugin/marketplace.json`、`plugins/<id>/.claude-plugin/` | Claude 严格校验、会话加载和 MCP 连接，Qoder 插件校验 |
| [Grok Build](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/09-plugins.md) | `.claude-plugin/marketplace.json`、`skills/` 和 `.mcp.json` | 沿用兼容格式，尚未验证桌面加载 |
| [Antigravity](https://antigravity.google/docs/build-plugins/) | `antigravity/<id>/` | 独立原生目录，严格校验技能和 MCP 服务数量 |
| Gemini CLI | `plugins/<id>/gemini-extension.json` | 扩展校验及 MCP |
| [CodeBuddy](https://www.codebuddy.ai/docs/cli/plugins-reference)、Cursor、TRAE | `plugins/<id>/` 下各自的隐藏清单目录 | 入口路径和 MCP 启动参数 |
| DeepSeek Harness | `plugins/<id>/package.json` 与 `dsh/` | 加载技能提供器，逐条列举和读取 |
| WorkBuddy | `plugins/<id>/scripts/configure_editor_host.py` | 在临时工作区生成并验证 9 个编辑器的 MCP 配置 |
| [OpenClaw](https://docs.openclaw.ai/plugins/bundles) | `plugins/<id>/` | 使用兼容的 Codex 包入口 |
| [MiniMax Code](https://github.com/MiniMax-AI/MiniMax-Code-Plugins/blob/main/docs/plugin-compatibility.md) | `plugins/<id>/plugin.json`、`skills/`，Craft 另带 `mcp.json` | 已验证可移植格式和 MCP。本机 0.7.1 构建提示市场不可用，未验收市场安装 |

Antigravity 本地验证应选择 `antigravity/<id>/`。本机版本的市场校验要求来源为 HTTPS 地址，不能直接读取 Codex 或 Claude 的本地市场路径。

四个办公 CLI 各带 setup 和 use 两个技能。实际调用还需本机厂商 CLI 和相应账号权限。九个 Craft 提供 MCP 编辑器服务，支持面板的宿主可请求 `ui://<id>/panel.html`。其他宿主可通过 `open_browser_editor` 打开本地编辑器，再用 `editor_status` 确认已连接。

宿主能发现插件、MCP 能响应、编辑器能连接和真实业务操作分别验收。桌面安装、登录、文档导出和厂商写操作需要单独验证。
