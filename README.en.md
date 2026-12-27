# Full Work Plugins

A marketplace line for everyday office work, following the catalog plus independent package layout of [Full Stack Plugins](https://github.com/partme-ai/full-stack-plugins). The four released plugins wrap the DingTalk, Lark, WeCom, and Tencent Meeting CLIs for messaging, documents, spreadsheets, calendars, and tasks.

The 13 Craft repositories now live under [full-work-plugins](https://github.com/full-work-plugins). Of the nine Craft plugins shared with ZCode, VectorCraft uses `0.2.4-dev.20261227.4`, DesignCraft uses `0.2.4-dev.20261227.3`, PdfCraft uses `0.2.4-dev.20261228.1`, and the other six use `0.2.4-dev.20261227.2`. The other four retain their previous versions. See [local source packages and verification](docs/source-marketplace.md) for the plugins shared with ZCode.

[Download the lightweight bundle of 13 plugins](https://github.com/partme-ai/full-work-plugins/releases/tag/v2026.12.28-rc.1). Keep hidden directories when extracting the ZIP. Run `python3 install-project.py --host trae --workspace <project>` for TRAE IDE or use `--host cursor` for Cursor CLI. The installer stops on existing MCP configuration and leaves the user profile unchanged. Craft downloads the pinned editor runtime on first use. See the [installation guide](docs/source-marketplace.md).

The [Agent Plugins 1.1.0 bundle](https://github.com/partme-ai/full-work-plugins/releases/download/v2026.12.28-rc.1/full-work-portable-1.1-2026.12.28-rc.1.zip) is available for clients that support this version. See the [installation guide](docs/source-marketplace.md) for Codex, ZCode, Kimi, Claude and Antigravity. Both bundles contain the same 150 skills.

The Codex marketplace ships all 150 skill entries for these 13 plugins, plus nine setup guides. The first editor startup still downloads the pinned runtime, references and scripts.

Run `python3 scripts/codex_market.py --check-prompt` to see which enabled skills appear in a fresh Codex session. See the [troubleshooting guide](docs/source-marketplace.md#核对-codex-默认会话的技能清单) for missing entries and ZCode errors mentioning `properties.steps`.

## Packages and sources

| Plugin | Local package | CLI source | Workflow source |
| --- | --- | --- | --- |
| [DingTalk CLI v0.1.6](https://github.com/full-work-plugins/dingtalk-cli-plugin/releases/tag/v0.1.6) | `../full-work-plugins-repositories/dingtalk-cli-plugin` | [DingTalk Workspace CLI](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli) | [ZCode dingtalk-cli](https://github.com/zai-org/zcode-plugins/tree/35fbf90512809331040e83ea07952b183cb78f8a/plugins/dingtalk-cli) |
| [Lark CLI v0.1.6](https://github.com/full-work-plugins/lark-cli-plugin/releases/tag/v0.1.6) | `../full-work-plugins-repositories/lark-cli-plugin` | [Lark CLI](https://github.com/larksuite/cli) | [ZCode lark-cli](https://github.com/zai-org/zcode-plugins/tree/35fbf90512809331040e83ea07952b183cb78f8a/plugins/lark-cli) |
| [WeCom CLI v0.1.7](https://github.com/full-work-plugins/wecom-cli-plugin/releases/tag/v0.1.7) | `../full-work-plugins-repositories/wecom-cli-plugin` | [WeCom CLI](https://github.com/WecomTeam/wecom-cli) | [ZCode wecom-cli](https://github.com/zai-org/zcode-plugins/tree/35fbf90512809331040e83ea07952b183cb78f8a/plugins/wecom-cli) |
| [Tencent Meeting CLI v0.1.5](https://github.com/full-work-plugins/tencent-meeting-cli-plugin/releases/tag/v0.1.5) | `../full-work-plugins-repositories/tencent-meeting-cli-plugin` | [Tencent Meeting CLI](https://github.com/TencentCloud/tencentmeeting-cli) | [ZCode tencent-meeting-cli](https://github.com/zai-org/zcode-plugins/tree/35fbf90512809331040e83ea07952b183cb78f8a/plugins/tencent-meeting-cli) |

## Install and use

Start with `https://github.com/partme-ai/full-work-plugins.git`. For clients that use the bundled catalog, run `python3 scripts/sync-market-release.py --gemini ./work-market` from the marketplace checkout. It checks the release digest and plugin versions before creating a new directory containing the catalog and an optional single Gemini CLI extension. See the [marketplace sync guide](docs/source-marketplace.md#从市场同步).

- In Codex or ZCode, add the `partme-ai/full-work-plugins` marketplace and select a plugin.
- In Kimi Code CLI, use `/plugins marketplace https://raw.githubusercontent.com/partme-ai/full-work-plugins/main/kimi-marketplace.json`.
- In Claude Code, run `/plugin marketplace add partme-ai/full-work-plugins`, then `/plugin install lark-cli@full-work-plugins`. Substitute the desired plugin ID.
- In Antigravity, use the [native catalog](https://raw.githubusercontent.com/partme-ai/full-work-plugins/main/antigravity/marketplace.json) or sync the complete `antigravity/` directory from the marketplace bundle. Importing the same plugins from Claude can duplicate editor registrations.

Office plugins provide setup and use skills. Run setup to check your local vendor CLI and account. Install vendor binaries and authenticate separately. For Craft plugins, use `editor_status` to check the connection and `open_browser_editor` to launch the local editor.

## Marketplace layout

`catalog.json` is the single source for marketplace metadata. `candidatePlugins` tracks local candidates; the public catalogs include the four office plugins and installable Craft prereleases. The generation and validation scripts are adapted from [Full Stack Plugins at `6d7cc12`](https://github.com/partme-ai/full-stack-plugins/tree/6d7cc1229ec9b9b62c3adeac527d5692c7361475). The generated files are `.agents/plugins/marketplace.json` (Codex), `marketplace.json` (ZCode), `kimi-marketplace.json` (Kimi), and the corresponding `cn-marketplace/` and `atomgit-marketplace/` channel outputs. `dsh/index.json` is a separate generated index. Plugin code lives in sibling repositories under `full-work-plugins-repositories/`.

The public catalogs contain 17 plugins. Claude Code lists all 17 plugins in `.claude-plugin/marketplace.json`. Antigravity lists the 13 plugins with native archives in `antigravity/marketplace.json`. Codex uses generated local package snapshots under `plugins/` so uninstalled cards can resolve branded images; the independently released package repositories remain the source of truth. The Chinese catalogs continue to use verified GitHub Release sources; Gitee and AtomGit mirrors have not been published.

## Validation and release gate

Run `python3 scripts/validate-candidates.py --catalog-only`, `node scripts/sync-marketplaces.mjs --remote`, `node scripts/sync-cn-marketplace.mjs`, `node scripts/sync-cn-marketplace.mjs --channel=atomgit`, and `node scripts/verify-channel-parity.mjs` to check generated outputs and remote Releases. CI checks out pinned plugin tags before validation.

Before moving a candidate into `plugins`, verify its independent version tag and Release, add its logo and repository marketplace manifest, generate the public host manifests, and validate the remote version. A feature branch is not a published installation source.

## DeepSeek Harness plugin index

Enable the experimental Custom plugin indexes bundle in DSH Plugins, then add this HTTPS index source in Discover:

```text
https://raw.githubusercontent.com/partme-ai/full-work-plugins/main/dsh/index.json
```

DSH has no built-in third-party index sources. This index pins immutable release commits from independent plugin repositories and installs each bundle from the repository root so skills and scripts are included. A local CLI and its authorization remain separate setup steps. Unpublished `local_candidate` entries stay out of the index. See the [official DSH plugin market guide](https://deepseek-harness.github.io/deepseek-harness/guide/plugin-market).
