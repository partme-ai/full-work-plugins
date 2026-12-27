---
name: dingtalk-cli-setup
description: 当用户要检查或安装钉钉 dws、确认登录身份或排查授权时使用。Check or install the latest DingTalk Workspace CLI (dws), reuse or authenticate an organization profile, and optionally install upstream Skills for the user's agent host.
---

# 设置钉钉 Workspace CLI

## 快速开始

- “看看这台电脑的 dws 能不能用于门店排班，先别安装。”
- “只检查钉钉环境检查所需的目标组织和现有配置名，先给我缺项清单。”
- “帮我复核钉钉环境检查，重点排查是否同名组织自动切换，按证据逐项说明。”

## 能力边界说明

钉钉协作人员什么时候用本技能？需要钉钉环境检查时，个人直接说目标。团队可补充偏好（是否只检查现有版本）、保留项和复核人代号。

- **擅长**　检查目标组织、制定钉钉环境检查步骤、复核现有配置名。
- **需补材料**　目标组织不明时给样本或说明；操作范围有歧义时给范围；现有配置名未定时先给方案。
- **不适用**　代替管理员开通组织权限，请向管理员说明目标产品与最小权限。不能代登录，改用本人授权入口；不能用写操作试权限，改查状态。

**禁止行为与隐私**　最小权限。组织标识、手机号和登录信息用代号替换。不记录口令、令牌、扫码内容或完整响应。授权链接只交给本人，不写入报告。禁止猜测数据或编造成功。

## 工作流

### Step 1　确认意图
先用当前命令帮助确认版本和参数，未授权时只列待办。
### Step 2　检查输入
核对dws 版本、组织和 profile。信息不足先按只读假设列方案，再问会改变结果的缺项。
### Step 3　安排顺序
多项任务先保全其他组织和群组设置，再处理影响判断的输入，最后调整偏好。
### Step 4　按下文操作
已授权安装时按官方步骤执行并回查版本；登录交给账号本人。
### Step 5　验证结果
只读请求只汇报观测。实际执行后，分别记录版本、身份和业务权限，未验证项留空。说明判断依据，缺证据标待核。

## 具体操作

这个 Skill 只负责 CLI、认证准备及用户单独要求的上游 Skills，不发送消息、不修改表格/文档或其他钉钉资源。

## 工作流

1. 检查当前 CLI：

   ```bash
   command -v dws
   dws version
   ```

   如果缺失，先向用户展示最新版安装方式；不要静默执行下载脚本：

   macOS/Linux 优先使用官方安装脚本的仅 CLI 模式，先下载到临时文件并审阅；获得安装授权后执行：

   ```bash
   install_dir="$(mktemp -d)" || exit 1
   curl -fsSL https://raw.githubusercontent.com/DingTalk-Real-AI/dingtalk-workspace-cli/main/scripts/install.sh -o "$install_dir/dws-install.sh" || exit 1
   # 暂停，审阅脚本并取得安装授权后单独执行下一行
   DWS_NO_SKILLS=1 sh "$install_dir/dws-install.sh"
   ```

   安装后按安装器提示把二进制目录加入 PATH，再运行 `command -v dws` 和 `dws version`。隔离验证可另设 `DWS_INSTALL_DIR` 指向临时目录。

   npm 备选 `npm install -g dingtalk-workspace-cli@latest` 的 postinstall 会安装/更新全局上游 Skills，不能把它当作仅 CLI 安装；仅在用户同时授权这项副作用时使用。`DWS_NO_SKILLS` 是 shell 安装器开关，不承诺对 npm 生效。单独 `--ignore-scripts` 会缺少解包后的二进制，不能报告安装完成。

   Windows 按[官方安装说明](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli#installation)核对当前 PowerShell 参数和 Skill 写入行为；中国大陆网络问题按官方 README 的镜像方式处理。升级先运行 `dws upgrade --check`；实际升级也可能重装上游 Skills，先说明影响并取得授权。

2. 本插件的两个 Skill 已足够调用 CLI。只有用户单独要求上游 Skills 时才安装；先查看帮助，选择实际使用的 Agent（ZCode 或 Claude Code）和目标目录，不固定选择 Claude Code：

   ```bash
   dws skill setup --help
   ```

   按当前帮助确认 `--target`（ZCode 对应 `zcode`）及 `--mode` 后再执行。该可选步骤会写入全局 Skills 或 Agent 兼容目录，先预览路径并确认，保留用户已选的子集；跳过不影响 CLI 就绪。

3. 先检查 `dws auth status --format json`，已有有效 profile 时直接复用。只有缺少认证或用户要求重登时，才在本机完成 OAuth 登录：

   ```bash
   dws auth login
   ```

   SSH、容器或无浏览器环境使用设备流：

   ```bash
   dws auth login --device
   ```

   组织可能要求管理员开启 CLI 访问或批准应用权限；遇到申请提示时停止并联系管理员。自建应用优先复用已保存在系统凭证库中的完整配置；确需新凭证时，让用户通过安全的本地输入/凭证管理器提供完整 `DWS_CLIENT_ID`、`DWS_CLIENT_SECRET` 环境变量对，再运行不带密钥参数的登录命令。不要把 Secret 放进 argv、shell 历史或聊天，也不输出环境变量值。

4. 验证认证和当前身份：

   ```bash
   dws auth status --format json
   dws profile list --format json
   ```

   必须读取 JSON 的 `authenticated` 字段；退出码 0 或 `success: true` 仅说明状态命令执行成功，`authenticated: false` 仍是未登录。`profiles` 必须非空，并验证选中 profile 的认证状态。状态检查可能自动刷新过期 token。

   多组织/多账号时要求用户选择明确的 `corpId:userId`，不要按名称猜选。

## 成功条件

只有 CLI 版本可用、`dws auth status --format json` 返回 `authenticated: true` 且至少有一个匹配的有效 profile 时才能报告“基础就绪”。上游 Skills 是可选项，不作为就绪条件；真实业务调用是否验证需另行说明。失败时说明 CLI 安装、组织授权、设备登录或 profile 阻塞项，并停止业务写操作。

## 参考

- [DingTalk Workspace CLI 官方仓库](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli)
- [官方安装与 Skill setup](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli#installation)

## Gotchas（常见误区）

1. **范围不清**　先答“暂按只读处理，缺少目标组织，请给脱敏样本或可访问位置”。不要只贴报错。
2. **同名组织自动切换**　核对组织标识，保留原默认配置。
3. **从名字推断当前组织**　检查当前 profile 的组织标识并脱敏展示。
4. **中途断开**　先核对本机状态与已生成的配置，不重置凭据。
5. **只看成功提示**　先核实现有配置名，再给状态摘要和缺少的权限。

## FAQ

**哪些信息必须先定？** 先确认目标组织和现有配置名。只要建议时可用虚构例子。
**能改默认值吗？** 可以指定是否只检查现有版本，和原要求冲突时先并列差异。
**最容易错在哪？** 同名组织自动切换。核对组织标识，保留原默认配置。
**如何独立检查？** 检查当前 profile 的组织标识并脱敏展示。
**超时能再来一次吗？** 先核对本机状态与已生成的配置，不重置凭据。
**团队交接看什么？** 交付状态摘要和缺少的权限。本例逐项核对是否满足“dws 版本、所选组织与授权状态分别有依据”。

遇到误用读[反例与修正](references/anti-patterns.md)，遇到缺项、冲突或交接读[进阶问答](references/faq-deep.md)。 试跑前可先看[带预期结果的请求](examples/review.json)。
