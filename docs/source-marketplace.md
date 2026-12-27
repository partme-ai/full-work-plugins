# 本地源码包与多宿主验证

在完整工作区的 `full-work-plugins/` 目录运行。构建工具读取相邻的独立插件仓和 [ZCode 的已提交市场清单](https://github.com/zai-org/zcode-plugins/blob/35fbf90512809331040e83ea07952b183cb78f8a/marketplace.json)。它按插件 ID 匹配 `catalog.json` 中的正式插件和候选插件，忽略研究仓的未提交改动。

## 对齐范围

| 插件 | ZCode 基线 | 本次发布版 |
| --- | --- | --- |
| dingtalk-cli | 0.1.1 | 0.1.6 |
| wecom-cli | 0.1.1 | 0.1.7 |
| lark-cli | 0.1.2 | 0.1.6 |
| tencent-meeting-cli | 0.1.3 | 0.1.5 |
| cadcraft、deckcraft、gridcraft、photocraft、soundcraft、wordcraft | 0.2.4 | 0.2.4-dev.20261227.2 |
| designcraft | 0.2.4 | 0.2.4-dev.20261227.3 |
| pdfcraft | 0.2.4 | 0.2.4-dev.20261228.1 |
| vectorcraft | 0.2.4 | 0.2.4-dev.20261227.4 |

每个插件仓的 `zcode.lock.json` 记录上游提交、目录树和版本。CLI 保留独立版本序列、账号检查和写操作确认。Craft 保留增强版编辑器和已有运行包的 SHA-256，插件版本与内置编辑器版本分别管理。EffectCraft、FigCraft、FilmCraft 和 LightCraft 在本次上游清单中没有同名条目。

本地构建优先读取 `../full-work-plugins-repositories/<插件名>-plugin/`，也兼容仍位于 `../full-aigc-plugins-repositories/` 的 Craft 检出。公开市场沿用 `catalog.json` 中固定的发布版本。源码变更尚未发布时，使用本地市场 `full-work-local`，避免引用尚不存在的标签。

## 按客户端选择安装包

| 使用环境 | 安装来源 | 说明 |
| --- | --- | --- |
| Codex、ZCode、Kimi、Claude 等本机客户端 | [兼容包](https://github.com/partme-ai/full-work-plugins/releases/download/v2026.12.28-rc.1/full-work-local-2026.12.28-rc.1.zip) | 保留 Agent Plugins 1.0.0 和各客户端的专用描述。Codex CLI 0.180.0 验证时会拒绝 1.1.0 入口。 |
| Antigravity | 兼容包内的 `antigravity/<id>/` | 使用原生清单，按下文的市场同步步骤检查。 |
| 支持 [Agent Plugins 1.1.0](https://agent-plugins.org/specification) 的客户端 | [标准包](https://github.com/partme-ai/full-work-plugins/releases/download/v2026.12.28-rc.1/full-work-portable-1.1-2026.12.28-rc.1.zip) | 每个 `portable-1.1/<id>/` 是独立插件根目录。请按客户端支持的市场方式同步。 |

两种压缩包共用 150 个技能的同一份内容。每个技能都包含使用条件、任务示例、误用修正和复核方法。9 个 Craft 保留编辑器启动器，首次启动按锁定摘要获取运行包。4 个办公插件需要相应厂商的 CLI 和用户账号。请在同一客户端仅启用同一插件的一个版本。

标准包 SHA-256 为 `6c61d1267f38e168214dfc5a5e1cbd71c5588a2de10e2f617998b7f2bc85e4c2`。构建时给下方命令添加 `--portable` 即可额外生成 `portable-1.1/`。未指定该参数时，仍只生成兼容目录。不要直接替换兼容目录内的 `plugin.json`。

## 构建与复测

需要 Git、Node.js 24 和 Python 3.9 或更高版本。每次构建指定一个新目录，已有目录不会被覆盖。

```sh
out="dist/source-$(git -C ../research/zcode-plugins rev-parse --short=7 HEAD)"
python3 -B scripts/tests/test_local_hosts.py
python3 scripts/build-source-marketplace.py "$out"
python3 scripts/verify-source-marketplace.py "$out"
```

构建时自动运行 `node --test scripts/tests/source-hosts.test.mjs`，核对上游版本、图标、宿主入口、技能清单及 DSH 加载。上游 HEAD 变化后，先审阅相关目录、市场字段和资源差异，再更新各仓的锁文件与实现。仅改提交号无法证明新行为兼容。

复测需要本机的 Codex、Claude Code、Antigravity、Gemini CLI 和 Qoder CLI，以及工作区的 portable 校验器和 ZCode 仓的 `scripts/validate.py`。脚本在临时 Codex 配置内登记本地市场，校验清单并逐个启动 MCP，核对版本、工具和面板资源。它还会对照版本、插件 ID 和相对路径检查 Claude、CodeBuddy 和 Cursor 三份本地市场清单，拒绝重复条目。该脚本不会安装插件、登录账号或调用业务接口。实际打开 Craft 时，首次启动可能需要联网获取固定运行包。

## 输出目录与入口

| 宿主 | 相对于输出目录的入口 | 验证范围 |
| --- | --- | --- |
| Codex | `.agents/plugins/marketplace.json` | 原生市场发现、插件版本、MCP |
| ZCode | `marketplace.json`、`plugins/<id>/.zcode-plugin/` | 上游校验器、面板资源与 MCP |
| [Kimi Code](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/plugins) | `kimi-marketplace.json` 或 `plugins/<id>/kimi.plugin.json` | 本地来源、技能目录及相对工作目录 |
| Claude Code、Qoder | `.claude-plugin/marketplace.json`、`plugins/<id>/.claude-plugin/` | Claude 严格校验、会话加载和 MCP 连接，Qoder 插件校验 |
| [Grok Build](https://docs.grok.com/build/features/skills-plugins-marketplaces) | `plugins/<id>/` | CLI 原生安装、技能清单和 MCP 工具发现 |
| [Cursor CLI](https://cursor.com/docs/cli/installation) | 本地插件目录、`install-cursor.py` | 项目技能文件和 MCP 工具发现。未验证已登录会话中的技能选择 |
| [Antigravity](https://antigravity.google/docs/build-plugins/) | `antigravity/<id>/` | 独立原生目录，严格校验技能和 MCP 服务数量 |
| Gemini CLI | `plugins/<id>/gemini-extension.json` | 扩展校验及 MCP |
| [CodeBuddy](https://www.codebuddy.ai/docs/cli/plugins-reference)、[WorkBuddy](https://www.codebuddy.cn/docs/workbuddy/Plugins) | `.codebuddy-plugin/marketplace.json` 和每个插件的 `.codebuddy-plugin/plugin.json` | WorkBuddy 内置 CLI 安装、技能加载、MCP 连接 |
| DeepSeek Harness | `plugins/<id>/package.json` 与 `dsh/` | 加载技能提供器，逐条列举和读取 |
| [TRAE](https://docs.trae.cn/ide_skills) | 插件内的 `.trae-plugin/plugin.json`、`skills/` 和编辑器启动脚本 | CLI 原生安装、技能和 MCP 工具发现、面板读取。IDE 可单独配置 |
| [OpenClaw](https://docs.openclaw.ai/plugins/bundles) | `plugins/<id>/` | 使用兼容的 Codex 包入口 |
| [MiniMax Code](https://github.com/MiniMax-AI/MiniMax-Code-Plugins/blob/main/docs/plugin-compatibility.md) | 插件根目录的 `plugin.json`、`skills/`，Craft 另带 `mcp.json` | 0.7.1 本地安装、启用状态、技能和 MCP 工具发现。该构建未开放市场命令 |

Antigravity 本地验证应选择 `antigravity/<id>/`。本机版本的市场校验要求来源为 HTTPS 地址，不能直接读取 Codex 或 Claude 的本地市场路径。

四个办公 CLI 各带 setup 和 use 两个技能。实际调用还需本机厂商 CLI 和相应账号权限。九个 Craft 提供 MCP 编辑器服务，支持面板的宿主可请求 `ui://<id>/panel.html`。其他宿主可通过 `open_browser_editor` 打开本地编辑器，再用 `editor_status` 确认已连接。

宿主能发现插件、MCP 能响应、编辑器能连接和真实业务操作分别验收。桌面安装、登录、文档导出和厂商写操作需要单独验证。

### 核对编辑器连接与命令清单

在同一会话内打开编辑器，等页面加载后调用 `editor_status`。返回 `attached: true` 后再查命令。首次打开可能需要多次检查。VectorCraft 的 `command_list` 返回数组，`list_commands` 返回包含 `count` 和 `commands` 的对象。使用 `query` 或 `menu` 筛选后，`count` 与返回的命令条数一致。

## 从市场同步

市场入口是 `https://github.com/partme-ai/full-work-plugins.git`。支持在线市场的客户端可直接添加该地址，再按插件 ID 安装。Codex、ZCode、Claude Code 和 WorkBuddy 使用 `<id>@full-work-plugins`，Kimi Code 使用该仓的 `kimi-marketplace.json`。DeepSeek Harness 从检出的市场运行 `node scripts/dsh-install.mjs --list`，再用 `--profile <名称> --only <逗号分隔的插件 ID>` 安装。脚本会解析仓库名和包名不同的条目。

已注册市场的 ZCode 客户端若仍显示旧版本，请先更新市场，再检查已安装插件的版本与作用范围。更新市场缓存不会保证已装插件一起升级。Kimi Code 在市场安装后可用 `/plugins reload` 重新加载。Antigravity 启用沙箱后，若读取市场技能时报告目录不可访问，可在该次会话中用 `--add-dir` 指定已安装插件的 `skills` 目录，保留沙箱并核对读取事件。详见 [ZCode 插件文档](https://zcode.z.ai/cn/docs/plugin)、[Kimi Code 插件文档](https://www.kimi.com/code/docs/kimi-code-cli/customization/plugins.html)和 [Antigravity 市场文档](https://antigravity.google/docs/marketplace/)。

需要本地市场的客户端使用以下命令。准备 Python 3.9 及以上版本、Node.js 24、Git 和各客户端。建议使用新的测试配置。示例使用空目录，生成后请保持目录路径稳定。

```sh
git clone --depth 1 --branch v2026.12.28-rc.1 https://github.com/partme-ai/full-work-plugins.git
cd full-work-plugins
dest="$(mktemp -d)/market"
python3 scripts/sync-market-release.py --gemini "$dest"
out="$dest/full-work-local"
```

脚本从此仓的固定发布地址请求整包，校验摘要、目录及清单中的版本。失败时请检查下载和版本，切勿跳过校验。`--gemini` 可省略。更新时同步到新目录，核对安装结果后再移除原目录。安装后请重新加载客户端。

**Gemini CLI** 会跳过没有安装完整性记录的目录。下方命令一次登记 `full-work-plugins` 扩展，包含 150 个技能和 9 个编辑器。不要把解压目录直接复制到 `.gemini/extensions`。

```sh
gemini extensions validate "$dest/gemini"
gemini extensions install "$dest/gemini"
gemini extensions list
gemini skills list --all
gemini mcp list
```

**Antigravity** 可用 `agy plugin validate https://raw.githubusercontent.com/partme-ai/full-work-plugins/v2026.12.28-rc.1/antigravity/marketplace.json --strict` 检查公开清单。CLI 若报告未知市场，可用以下命令在独立配置中同步原生市场目录。请勿叠加 `agy plugin import claude`，否则同一插件可能加载两份编辑器配置。

```sh
sandbox="$(mktemp -d)"
(
  set -e
  export HOME="$sandbox"
  mkdir -p "$HOME/.gemini/config"
  cp -R "$out/antigravity" "$HOME/.gemini/config/plugins"
  agy plugin list --json
)
```

**CodeBuddy** 在已有同名目录时可能报告克隆失败却返回成功退出码。可用 `codebuddy plugin marketplace add "$out"` 添加已同步的 `full-work-local` 市场，然后按 `<id>@full-work-local` 安装。检查启用状态、列表和实际命令输出。

## 五个客户端的本地安装

下文的 `out` 取自[从市场同步](#从市场同步)。ZIP 的 SHA-256 为 `69d90e15852e6d86d93c13422327006aab6682858ea5ea784d30e98d24c3f861`。下方每种安装方式择一使用，避免在同一项目重复注册插件。原生安装命令作用于当前用户，测试时请使用独立配置。

以下路径以构建目录或解压后的 `full-work-local/` 为根。请保留隐藏目录。轻量包保留启动器和运行包锁文件，首次使用 Craft 需要联网。建议使用新建的测试用户目录和空项目验证，已有同名插件时先检查来源和版本，避免覆盖本机配置。

**WorkBuddy** 在 macOS 5.13.2 中可以调用应用随附的插件管理器。以下示例在子 Shell 中设置临时环境，`out` 指向上面的构建目录。测试目录保留在 `sandbox` 所指位置。

```sh
market="$(cd "$out" && pwd)"
sandbox="$(mktemp -d)"
(
  set -e
  export HOME="$sandbox"
  export CODEBUDDY_CONFIG_DIR="$HOME/.workbuddy" WORKBUDDY_CONFIG_DIR="$HOME/.workbuddy"
  wb="/Applications/WorkBuddy.app/Contents/Resources/app.asar.unpacked/cli/dist/codebuddy-lite-wb.mjs"
  cd "$sandbox"
  node "$wb" plugin marketplace add "$market"
  for dir in "$market"/plugins/*; do
    node "$wb" plugin install "${dir##*/}@full-work-local"
  done
  node "$wb" plugin list --json
)
```

确认 13 条记录均已启用，再检查新会话中的技能与编辑器连接。内置 CLI 路径随应用版本变化。本次还从运行日志逐个核对了 150 个技能和 9 个 MCP 连接。

**MiniMax Code** 0.7.1 的此构建未开放第三方在线市场。整包导入后会跳过超限的本地插件。每个插件至多 1024 个文件，单文件不超过 16 MiB，总量不超过 64 MiB。请使用轻量包。直接解压完整开发仓或带 `ui/dist` 的发布包可能漏装，对照 `installed` 的实际插件列表检查。

```sh
market="$(cd "$out" && pwd)"
sandbox="$(mktemp -d)"
(
  set -e
  export HOME="$sandbox"
  cd "$sandbox"
  mkdir -p "$HOME/.minimax"
  cp -R "$market/plugins" "$HOME/.minimax/plugins"
  mcode plugin list --json
)
```

每条记录的 `installed` 和 `enabled` 均应为真。`capabilities` 中的技能数合计 150，MCP 服务合计 9。本次还核对了运行时登记的 418 个工具。模型会话需要另行登录。

**[TRAE CLI](https://docs.trae.cn/cli_plugins?lang=zh)** 0.226.0 可以从公开市场直接安装。下方通过同步得到的市场目录确定本批 13 个 ID。

```sh
market="$(cd "$out" && pwd)"
traecli plugin marketplace add https://github.com/partme-ai/full-work-plugins.git
for dir in "$market"/plugins/*; do
  traecli plugin install "${dir##*/}@full-work-plugins" --type marketplace || break
  traecli plugin validate "${dir##*/}" || break
done
traecli plugin list
traecli mcp list --json
```

应列出 13 个市场条目。如旧缓存只显示安装引导，请更新市场和对应插件，重开会话后核对技能。此次通过 TRAE 的 app-server 读取到 150 个插件技能、418 个 MCP 工具和 9 份编辑器面板。

**TRAE IDE** 使用同一份市场包里的项目安装器。在 macOS 的 TRAE 3.6.2 上，向用户配置执行 `--add-mcp` 可能把已有的 `mcpServers` 改写成另一种结构，指定 `--profile` 也未能隔离这次写入。请使用下方命令，保留市场目录的绝对路径。

```sh
market="$(cd "$out" && pwd)"
project="$(mktemp -d)"
python3 "$market/install-project.py" --host trae --workspace "$project" && trae "$project"
```

安装器核对市场版本和各插件的 TRAE 入口，将 150 个技能复制到项目的 `.trae/skills/`，把 9 个编辑器写入项目的 `.trae/mcp.json`。已有 MCP 文件、同名技能或指向外部目录的链接会使检查停止。遇到冲突时请在新目录复测，保留原配置。安装器不会修改用户级开关。

在 TRAE 的设置 → MCP 中检查“启用项目级 MCP”。该开关会影响其他项目，请先审查即将加载的配置，再决定是否启用。关闭时仍可读取指南。启用后请复核服务与 [Agent 工具选择](https://docs.trae.cn/ide_use-mcp-servers-in-agents)，在新会话中请求检查一个编辑器的当前状态。以实际调用记录和返回值确认连通性。需要编辑时，另行核对窗口和文档。详见[项目级导入说明](https://docs.trae.cn/ide_add-mcp-servers?_lang=zh)和[工具未被识别的排查步骤](https://docs.trae.cn/ide_troubleshoot-mcp-server-related-issues)。

**Grok Build** 2.0.25 支持原生安装。先审查来源，再按客户端提示确认是否信任。检查 `inspect` 中每个插件的启用状态、技能和服务。插件自带的服务可能不出现在 `grok mcp list` 中，直接按名称查询工具。

```sh
market="$(cd "$out" && pwd)"
grok plugin marketplace add "$market"
grok plugin marketplace list
# 显式限定来源，其他已登记的市场离线时也能定位到已校验的市场。
for dir in "$market"/plugins/*; do
  grok plugin install "${dir##*/}@full-work-local" --trust || break
done
grok plugin list --json
grok inspect --json
grok mcp list-tools cadcraft-editor
```

本次检测到 150 个插件技能和 9 条独立的 `open` 命令。9 个编辑器各自返回的工具名称与插件锁文件一致。

**Cursor CLI** 在线市场需要登录。项目安装可从已校验的整包同步。2026.12.23-045d656 的 `mcp` 子命令没有从 `--plugin-dir` 自动导入服务。项目模式将 150 个技能放到 `.cursor/skills/`，并向新建的 `.cursor/mcp.json` 写入 9 个编辑器的绝对路径。由项目指定工作目录，请保留解压目录并避免将含本机路径的配置提交给其他用户。以下示例只创建临时项目。

```sh
market="$(cd "$out" && pwd)"
project="$(mktemp -d)"
python3 "$market/install-cursor.py" --workspace "$project"
(
  cd "$project" || exit 1
  cursor-agent mcp list
  # 先核对服务名、路径和来源，确认信任后逐一启用。
  for dir in "$market"/plugins/*craft; do
    cursor-agent mcp enable "${dir##*/}-editor" || break
    cursor-agent mcp list-tools "${dir##*/}-editor" || break
  done
  cursor-agent mcp list
)
```

若已经使用 `~/.cursor/plugins/local/<id>/` 加载插件，可加 `--mcp-only` 跳过项目技能复制。已有配置或同名技能时脚本会停止。需要合并时先在空项目生成样例，再逐项核对项目路径与服务。重新打开目标项目或启动新会话使技能生效。验收时 9 个服务均为 `ready`，418 个工具名与各插件锁文件一致。Cursor CLI 的市场子命令不提供已加载技能列表，文件核对无法证明已登录会话完成了技能选择。

## 办公插件的使用边界

安装包不携带厂商二进制或账号凭据。按 setup 技能检查 `dws`、`lark-cli`、`tmeet` 和 `wecom-cli`。不要仅凭进程退出码判断授权状态。未登录时钉钉的 JSON 可同时出现 `success: true` 和 `authenticated: false`，腾讯会议和企业微信也可能返回退出码 0。飞书尚未配置时可能在预览阶段就要求配置应用。使用业务命令前确认身份和目标权限，登录及远端写操作另行确认。

## 核对 Codex 默认会话的技能清单

从 rc.11 起，上述 9 个 Craft 的 Codex 入口直接随市场提供固定发布包内的 142 份 `SKILL.md` 和 43 份 `agents/openai.yaml`。加上 4 个办公 CLI 的 8 个技能，合计 150 项业务技能。另有 9 个安装引导。技能目录可在编辑器启动前读取，调用时仍需等待编辑器下载并校验运行包，补齐参考资料与脚本。

已有用户请在原市场更新并刷新已安装的插件。如果缓存仍只有安装引导，检查编辑器启动状态，再新建会话核对。使用原插件版本号的客户端可能保留缓存。下方检查会区分仅有安装引导和技能已载入两种情况。目录完整时，模型仍会根据用户问题选择是否调用技能。

在实际工作目录运行以下命令。将路径换成本市场的克隆目录。使用支持 `debug prompt-input` 的 Codex 和 Python 3.11 以上版本。

```sh
python3 /path/to/full-work-plugins/scripts/codex_market.py --check-prompt
```

检查桌面版时，在 `--check-prompt` 后传入该应用内置的 Codex 可执行文件路径。脚本使用该程序和当前配置，比较启用清单与新会话中列出的插件限定名。它不向模型发问，也不打印提示正文。缺项时列出名称并返回非零退出码。九个编辑器还有安装引导入口，请单独核对业务技能数量。若同名插件来自多个市场，还需从实际读取路径核实来源。

在本机的多市场环境中，桌面版内置 Codex 0.180.0-alpha.5.1 执行同一项检查时观察到以下结果。其他环境的总量、顺序与可见范围可能不同。

| 上下文预算和路径设置 | 在提示中列出的业务技能 |
| --- | --- |
| 调整前 | 51 / 150 |
| 只增大预算 | 101 / 150 |
| 只压缩路径 | 105 / 150 |
| 同时调整两项 | 150 / 150 |

如果确认缺项，先用 `codex features list` 核对当前版本支持的功能。路径压缩 `compress_skill_paths` 尚在开发中。要保留其他市场的技能，可按需合并以下字段到 Codex 配置文件的已有表内，避免重复声明。增大[技能上下文预算](https://learn.chatgpt.com/docs/config-file/config-reference)可能增加每轮输入量。重启客户端并新建会话后复查。要恢复设置，请将这两个字段还原到修改前的值，原来没有的字段直接移除。

```toml
[skills]
max_context_tokens = 10000

[features]
compress_skill_paths = true
```

## ZCode 的工具参数校验失败

如果模型在加载更多工具后报告 `tools.function.parameters` 和 `properties.steps`，先确认同一会话中哪些服务提供了该字段。可以通过 [ZCode 的 MCP 配置](https://zcode.z.ai/cn/docs/mcp-services)逐个检查对应服务。仅当已使用 `rea-agents@6.5.0` 且错误来自该服务的输入定义时，可在 ZCode 现有的 `mcp.servers.rea.env` 中合并 `"REA_MCP_INPUT_SCHEMA_PROFILE": "compact"`。保留其他环境变量，不需要添加新的服务。

重启相关服务并在新会话重试原问题。本机复测时 REA 保留了 207 个工具，完整请求仍包含 709 个工具。九个编辑器的连接状态查询均成功返回。状态为 `attached=false` 说明当前没有实时页面。请另行检查编辑操作和结果。若需撤销，仅还原该环境变量。

## Codex 同时安装了很多技能时

更新市场及已安装插件后请新建会话。DesignCraft、PdfCraft 和 VectorCraft 的专业入口允许自然语言匹配，具体任务仍由模型选用。Codex 会按上下文预算裁剪技能清单，详见[官方说明](https://learn.chatgpt.com/docs/build-skills)。

如果其他市场或个人技能过多，可以在工作项目中使用市场仓库的临时启动脚本。下列命令中的目录指已从本市场克隆的目录。要求 Python 3.11+，以及支持 app-server 和 skills.config 的 Codex CLI。

```sh
python3 /path/to/full-work-plugins/scripts/codex_market.py --check
python3 /path/to/full-work-plugins/scripts/codex_market.py
```

第一条列出本市场启用的入口数量，其中包含安装引导。第二条只在这次 CLI 会话中保留系统技能和本市场已启用的技能，将技能上下文预算设为 10000。其他个人、项目和插件技能在本次会话内不可用。脚本不会写入 Codex 设置或安装插件。直接启动 Codex 即可使用原配置。请在目标工作目录中启动，不要在参数里另行切换目录或覆盖技能配置。

## 在新会话中核对触发

先在客户端核对来源、版本和启用状态，再新建会话。用实际任务提问，第一轮不指定技能名。例如：

- “我换了电脑，想看看钉钉 dws 能不能用。只检查环境，先别安装。”预期加载设置技能，缺少程序时应停止。
- “帮我拟一封到货延期函，订单 S29 从 6 月 3 日改到 6 月 9 日，要求 6 月 1 日前答复。用 WordCraft 起草，先别发。”核对订单号、三个日期及草稿状态。
- “用 GridCraft 核对 D4=C4*B4、D5=C4*B5、D6=C6*B6 的行引用。”应指出 D5 引用了上一行。按各行独立计算时，建议改为 C5*B5。

查看工具事件中的技能名及加载结果，并单独核对回答、编辑器操作和交付物。只有回答时，无法判断客户端是否加载了对应技能。对照测试可提示客户端自动选择已安装技能，和首次自然提问分开记录。请勿把录入真实账号、对外发送或修改业务数据当作安装测试。

Claude Code 在技能较多时可能省略部分描述。可用 `/doctor` 检查，再按[官方技能文档](https://code.claude.com/docs/en/skills)仅为当前进程调整 `SLASH_COMMAND_TOOL_CHAR_BUDGET`，重试原问题。记录该次测试的设置，勿将对照结果计入默认设置下的触发率。
