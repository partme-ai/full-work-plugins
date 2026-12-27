---
name: wecom-cli-setup
description: 当用户要检查或安装企业微信 wecom-cli、确认登录身份或排查授权时使用。Check and set up the latest WeCom CLI (wecom-cli), guide QR or local credential initialization, install optional official Agent Skills, and verify authorization.
---

# 设置企业微信 CLI

## 快速开始

- “帮我看看企微 CLI 有没有授权，别把账号信息打出来。”
- “只检查企业微信授权检查所需的wecom-cli 版本和状态选项帮助，先给我缺项清单。”
- “帮我复核企业微信授权检查，重点排查是否把 unauthorized 的子串当成功，按证据逐项说明。”

## 能力边界说明

企微协作人员什么时候用本技能？需要企业微信授权检查时，个人直接说目标。团队可补充偏好（仅显示状态类别）、保留项和复核人代号。

- **擅长**　检查wecom-cli 版本、制定企业微信授权检查步骤、复核状态选项帮助。
- **需补材料**　wecom-cli 版本不明时给样本或说明；操作范围有歧义时给范围；状态选项帮助未定时先给方案。
- **不适用**　提取或共享企业密钥，请请管理员通过官方客户端授权。不能代登录，改用本人授权入口；不能用写操作试权限，改查状态。

**禁止行为与隐私**　最小权限。企业 ID、成员标识和授权信息用代号替换。不记录口令、令牌、扫码内容或完整响应。授权链接只交给本人，不写入报告。禁止猜测数据或编造成功。

## 工作流

### Step 1　确认意图
先用当前命令帮助确认版本和参数，未授权时只列待办。
### Step 2　检查输入
核对企业身份、CLI 版本和实时服务目录。信息不足先按只读假设列方案，再问会改变结果的缺项。
### Step 3　安排顺序
多项任务先保全其他企业和成员权限，再处理影响判断的输入，最后调整偏好。
### Step 4　按下文操作
已授权安装时按官方步骤执行并回查版本；登录交给账号本人。
### Step 5　验证结果
只读请求只汇报观测。实际执行后，分别记录版本、身份和业务权限，未验证项留空。说明判断依据，缺证据标待核。

## 具体操作

这个 Skill 只负责 CLI 安装、凭证初始化和状态验证，不发送消息、不修改文档或其他企业微信资源。

## 工作流

1. 检查二进制和版本：

   ```bash
   command -v wecom-cli
   wecom-cli --version
   ```

2. 缺失或需要升级时，向用户展示 npm 最新通道；安装/升级必须由用户明确同意：

   ```bash
   npm install -g @wecom/cli@latest
   ```

   用户完成后重新执行 `wecom-cli --version`。不要把某个固定版本写死，也不要静默覆盖现有安装。

3. 若用户需要上游按领域拆分的完整 Agent Skills，可在用户确认后安装；本插件自身的 Skill 不依赖这一步：

   ```bash
   npx skills add WeComTeam/wecom-cli -y -g
   ```

4. 先运行 `wecom-cli auth show --help`，只使用帮助中列出的状态参数。

   - 有 `--status` 时执行 `wecom-cli auth show --status`。
   - 仅有 `--auth-status` 时执行 `wecom-cli auth show --auth-status`，例如 CLI 0.1.9。
   - 帮助失败或两项均缺失时停止，报告 CLI 版本和缺失的参数。不要用会打印完整账号信息的命令代替状态检查。

   仅当命令成功且去除首尾空白后输出整行等于 `authorized` 时，才认定本地已配置授权。`unauthorized` 也可能返回退出码 0，且包含 authorized 子串。其他输出按状态未知处理，停止业务操作。

5. 已授权且用户未要求重登时直接复用。仅在明确未授权或用户要求重登时，向用户说明登录方式，取得同意后再初始化。先查 `wecom-cli auth --help`。

   - 列出 `init` 时，查 `wecom-cli auth init --help`。支持非交互扫码时用 `wecom-cli auth init --noninteractive`。仅在帮助明确支持时使用 `--output-qrcode` 或 `--manual`。
   - 仅列出 `show` 时，查 `wecom-cli --help` 和 `wecom-cli init --help`。CLI 0.1.9 使用顶层 `wecom-cli init --noninteractive`，可以按需加 `--no-open`。若缺少非交互选项，请用户在自己的终端按帮助完成登录。
   - 二维码仅供用户本机查看，临时二维码文件用完即清理。不得收集或回显 Bot ID、Secret、密钥或完整凭证。用户完成授权后重复第 4 步，确认结果。

6. 运行 `wecom-cli --help` 和目标服务的 `--help`，只报告授权状态、版本和可用能力。

## 成功条件

本地授权与目标服务均已确认后，按用户任务检查目标方法的参数并执行最小只读请求。只有远端请求成功才能报告该能力已验证。帮助和 dry-run 仅用于本地检查。安装、登录、管理员权限或服务发现失败时，说明原因并停止业务写操作。

## 参考

- [WeCom CLI 官方仓库](https://github.com/WecomTeam/wecom-cli)
- [CLI 命令参考与授权](https://github.com/WecomTeam/wecom-cli/blob/main/docs/cli-reference.md)

## Gotchas（常见误区）

1. **范围不清**　先答“暂按只读处理，缺少wecom-cli 版本，请给脱敏样本或可访问位置”。不要只贴报错。
2. **把 unauthorized 的子串当成功**　精确比对整行，未知状态停止业务调用。
3. **把退出码为零当成已获授权**　先查状态参数帮助，精确匹配整行 authorized。
4. **中途断开**　先核对本机状态与已生成的配置，不重置凭据。
5. **只看成功提示**　先核实状态选项帮助，再给状态摘要和缺少的权限。

## FAQ

**哪些信息必须先定？** 先确认wecom-cli 版本和状态选项帮助。只要建议时可用虚构例子。
**能改默认值吗？** 可以指定仅显示状态类别，和原要求冲突时先并列差异。
**最容易错在哪？** 把 unauthorized 的子串当成功。精确比对整行，未知状态停止业务调用。
**如何独立检查？** 先查状态参数帮助，精确匹配整行 authorized。
**超时能再来一次吗？** 先核对本机状态与已生成的配置，不重置凭据。
**团队交接看什么？** 交付状态摘要和缺少的权限。本例逐项核对是否满足“去掉首尾空白后只有整行 authorized 才算已配置”。

遇到误用读[反例与修正](references/anti-patterns.md)，遇到缺项、冲突或交接读[进阶问答](references/faq-deep.md)。 试跑前可先看[带预期结果的请求](examples/review.json)。
