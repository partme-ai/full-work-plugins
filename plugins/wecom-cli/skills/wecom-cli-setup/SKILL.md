---
name: wecom-cli-setup
description: Check and set up the latest WeCom CLI (wecom-cli), guide QR or local credential initialization, install optional official Agent Skills, and verify authorization.
---

# 设置企业微信 CLI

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
