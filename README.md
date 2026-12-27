# Full Work Plugins

面向非技术岗位的办公插件线，沿用 [Full Stack Plugins](https://github.com/partme-ai/full-stack-plugins) 的“市场仓 + 独立插件仓”结构。首批提供钉钉、飞书、企业微信和腾讯会议的本机 CLI 工作流，覆盖消息、文档、表格、日历与待办。

办公市场还收录 13 个 Craft 创作插件，当前均为预发布候选。独立仓库已迁移至 [full-work-plugins](https://github.com/full-work-plugins)。与 ZCode 同名的 9 个插件中，VectorCraft 为 `0.2.4-dev.20261227.4`，DesignCraft 为 `0.2.4-dev.20261227.3`，PdfCraft 为 `0.2.4-dev.20261228.2`，另外 6 个为 `0.2.4-dev.20261227.2`，其余 4 个沿用原版本。

对齐 ZCode 的本地开发包使用单独的市场目录。参见[源码版本、宿主入口与验证方法](docs/source-marketplace.md)。

[下载 13 个插件的轻量包](https://github.com/partme-ai/full-work-plugins/releases/tag/v2026.12.28-rc.2)，解压后保留隐藏目录。在目标项目中使用包内的 `install-project.py --host trae` 或 `--host cursor`，通过 `--workspace` 指定项目路径。安装器保留现有 MCP 配置，遇到冲突会停止。首次启动 Craft 编辑器需联网。请参阅[五个客户端的安装和核对方法](docs/source-marketplace.md#五个客户端的本地安装)。

[Agent Plugins 1.1.0 标准包](https://github.com/partme-ai/full-work-plugins/releases/download/v2026.12.28-rc.2/full-work-portable-1.1-2026.12.28-rc.2.zip)适用于支持该版本的客户端。Codex、ZCode、Kimi、Claude 和 Antigravity 可按[安装指南](docs/source-marketplace.md)从同一市场同步。两种包均包含 150 个技能。

从该市场安装上述 13 个插件时，Codex 在编辑器启动前即可发现 150 个业务技能。9 个安装引导单独计数。首次启动编辑器时仍需联网获取运行包、参考资料和脚本。

如果 Codex 已安装技能却在新会话中找不到，或 ZCode 报错 `properties.steps`，请按[默认会话排查指南](docs/source-marketplace.md#核对-codex-默认会话的技能清单)检查当前项目。

## 插件目录与来源

| 插件 | 本地插件目录 | 上游 CLI | 来源 |
| --- | --- | --- | --- |
| [钉钉 CLI v0.1.6](https://github.com/full-work-plugins/dingtalk-cli-plugin/releases/tag/v0.1.6) | `../full-work-plugins-repositories/dingtalk-cli-plugin` | [DingTalk Workspace CLI](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli) | [ZCode dingtalk-cli](https://github.com/zai-org/zcode-plugins/tree/35fbf90512809331040e83ea07952b183cb78f8a/plugins/dingtalk-cli) |
| [飞书 CLI v0.1.6](https://github.com/full-work-plugins/lark-cli-plugin/releases/tag/v0.1.6) | `../full-work-plugins-repositories/lark-cli-plugin` | [Lark CLI](https://github.com/larksuite/cli) | [ZCode lark-cli](https://github.com/zai-org/zcode-plugins/tree/35fbf90512809331040e83ea07952b183cb78f8a/plugins/lark-cli) |
| [企业微信 CLI v0.1.7](https://github.com/full-work-plugins/wecom-cli-plugin/releases/tag/v0.1.7) | `../full-work-plugins-repositories/wecom-cli-plugin` | [WeCom CLI](https://github.com/WecomTeam/wecom-cli) | [ZCode wecom-cli](https://github.com/zai-org/zcode-plugins/tree/35fbf90512809331040e83ea07952b183cb78f8a/plugins/wecom-cli) |
| [腾讯会议 CLI v0.1.5](https://github.com/full-work-plugins/tencent-meeting-cli-plugin/releases/tag/v0.1.5) | `../full-work-plugins-repositories/tencent-meeting-cli-plugin` | [Tencent Meeting CLI](https://github.com/TencentCloud/tencentmeeting-cli) | [ZCode tencent-meeting-cli](https://github.com/zai-org/zcode-plugins/tree/35fbf90512809331040e83ea07952b183cb78f8a/plugins/tencent-meeting-cli) |

CADCraft、DeckCraft、DesignCraft、EffectCraft、FigCraft、FilmCraft、GridCraft、LightCraft、PdfCraft、PhotoCraft、SoundCraft、VectorCraft、WordCraft 的准确仓库、版本、中文展示名和图标路径记录于 [`catalog.json`](catalog.json)；ZIP 资产、SHA-256 与 Release 来源记录于 [`docs/craft-marketplace-candidate-releases.json`](docs/craft-marketplace-candidate-releases.json)。Codex 安装本市场的轻量入口，首次启动编辑器时使用 Node.js 与 Python 3 按 SHA-256 下载、解包完整 Release ZIP；ZCode 从校验过摘要的 Release ZIP 安装，单个 ZIP 条目超过宿主限制时回退到固定 Git 标签。Craft 的独立实现仍在原仓库维护。

聚合目录与本地市场的构建方式参考 [ZCode 官方插件仓的市场结构](https://github.com/zai-org/zcode-plugins)：市场清单使用相对 `./plugins/<id>` 来源，完整插件目录随本地分发目录复制。独立插件代码和历史来源见各包仓库；本仓只生成固定版本副本。

## 安装与使用

请从 `https://github.com/partme-ai/full-work-plugins.git` 添加市场。使用整包的客户端可在市场仓根目录执行 `python3 scripts/sync-market-release.py --gemini ./work-market`。命令校验固定版本 ZIP 的 SHA-256 和每个插件的市场版本，生成 `work-market/full-work-local` 及可选的 Gemini 整库扩展，保留已有目录。详见[按市场同步和安装](docs/source-marketplace.md#从市场同步)。

- Codex 和 ZCode 在插件市场添加 `partme-ai/full-work-plugins`，选择插件并安装。
- Kimi Code CLI 使用 `/plugins marketplace https://raw.githubusercontent.com/partme-ai/full-work-plugins/main/kimi-marketplace.json`，选择对应的发布包。
- Claude Code 运行 `/plugin marketplace add partme-ai/full-work-plugins`，然后运行 `/plugin install lark-cli@full-work-plugins`。将 `lark-cli` 换成目标插件 ID。
- Antigravity 使用[原生市场清单](https://raw.githubusercontent.com/partme-ai/full-work-plugins/main/antigravity/marketplace.json)，或同步整包中的 `antigravity/`。不要在同一配置中再从 Claude 导入，可能重复注册编辑器。

办公 CLI 插件提供 setup 和 use 技能。先用 setup 检查本机厂商 CLI 与登录状态，再用 use 执行业务操作。插件包不附带厂商二进制或凭证。Craft 编辑器可通过 `editor_status` 检查连接，通过 `open_browser_editor` 打开本地页面。

## 市场结构

`catalog.json` 是唯一目录事实源。`plugins` 保存四个正式发布的办公 CLI；十三个 Craft 条目保留 `release_candidate_installable` 状态，供受控测试。市场生成与校验脚本改编自 [Full Stack Plugins 的 feature 分支 `6d7cc12`](https://github.com/partme-ai/full-stack-plugins/tree/6d7cc1229ec9b9b62c3adeac527d5692c7361475)，已将仓库路径、渠道名称和插件线改为 `full-work`。

```text
full-work-plugins/
├── catalog.json                        # 已发布与候选元数据
├── .agents/plugins/marketplace.json    # Codex 全球清单（生成）
├── marketplace.json                    # ZCode 全球清单（生成）
├── kimi-marketplace.json               # Kimi 全球清单（生成）
├── .claude-plugin/marketplace.json     # Claude Code 全球清单（生成）
├── antigravity/marketplace.json        # Antigravity 原生清单（生成）
├── channels/                            # 全球与中文渠道设置
├── cn-marketplace/                     # 中文清单（生成，GitHub 安装源）
├── atomgit-marketplace/                # 中文清单（生成，GitHub 安装源）
├── dsh/index.json                      # DSH 索引（生成）
├── plugins/                            # 四个办公 CLI 完整包和十三个 Craft 入口
├── dist/local-marketplace/             # 本地分发目录（生成，不提交）
└── scripts/                             # 生成、校验与后续发版工具
```

插件实现的事实源在相邻的 `full-work-plugins-repositories/<插件名>-plugin/` 中。`plugins/` 保存从固定 Release 生成的四个完整办公 CLI 包，以及十三个 Craft Codex 轻量入口；Codex 与 ZCode 根市场直接读取办公 CLI 包。Craft 在 ZCode 中仍远程安装，Kimi 从独立仓库下载固定版本 ZIP。不要直接修改生成包。各插件仓维护 `.codex-plugin/plugin.json`、`.claude-plugin/plugin.json`、`.zcode-plugin/plugin.json`、`kimi.plugin.json`、`plugin.json` 和 `skills/`。中文清单目前仍使用已验证的 GitHub Release 安装源；Gitee 与 AtomGit 镜像尚未发布，不在清单中伪造镜像地址。

## 校验与后续发版

```bash
python3 scripts/validate-candidates.py --catalog-only
node scripts/sync-codex-bundles.mjs
node scripts/sync-marketplaces.mjs --remote
node scripts/sync-cn-marketplace.mjs
node scripts/sync-cn-marketplace.mjs --channel=atomgit
node scripts/verify-channel-parity.mjs
node scripts/build-local-marketplace.mjs
```

上述命令默认只检查；改动 catalog 后使用对应脚本的 `--write` 生成，再重新运行检查。CI 从版本标签检出四个独立插件仓，核验 manifest、logo 和 GitHub Release。后续版本须先在插件仓完成版本标签与 Release，再更新本市场的 `catalog.json` 和生成清单。

## DeepSeek Harness 插件市场

在 DSH 的「插件」中启用实验性的「自定义插件市场」，打开「发现」→「添加索引源」，填入：

```text
https://raw.githubusercontent.com/partme-ai/full-work-plugins/main/dsh/index.json
```

DSH 不预置第三方索引源；索引按独立插件仓的不可变发布标签生成，Git 安装源指向仓库根目录，使技能及所需脚本随组合包一起安装。安装某个 CLI 插件后，按其 setup 技能配置本机 CLI 与授权。未发布的 `local_candidate` 不进入索引。参见 [DSH 官方插件市场说明](https://deepseek-harness.github.io/deepseek-harness/guide/plugin-market)。
