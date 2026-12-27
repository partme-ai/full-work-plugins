---
name: wecom-cli-use
description: Use WeCom CLI (wecom-cli) for messages, docs, sheets, mail, calendar, meetings, contacts, and todos after setup, with live schema discovery and write confirmation.
---

# 使用企业微信 CLI

使用本机 `wecom-cli` 完成企业微信操作。若本回合没有可信的设置结果，先按 **`wecom-cli-setup`** 检查。若缺少该技能，取得用户同意后可运行 `npx skills add full-work-plugins/wecom-cli-plugin --skill wecom-cli-setup`。

## 命令选择

1. 先运行 `wecom-cli auth show --help`，只使用帮助中列出的状态参数。

   - 有 `--status` 时执行 `wecom-cli auth show --status`。
   - 仅有 `--auth-status` 时执行 `wecom-cli auth show --auth-status`，例如 CLI 0.1.9。
   - 帮助失败或两项均缺失时停止，报告 CLI 版本和缺失的参数。不要用会打印完整账号信息的命令代替状态检查。

   仅当命令成功且去除首尾空白后输出整行等于 `authorized` 时，才认定本地已配置授权。`unauthorized` 也可能返回退出码 0，且包含 authorized 子串。其他输出按状态未知处理，停止业务操作。

   未授权时转入设置流程。远端拒绝时报告实际错误，不重复初始化或自动扩权。

2. 服务目录和 schema 是动态 discovery，必须以当前 CLI 帮助为准：

   ```bash
   wecom-cli --help
   wecom-cli <service> --help
   wecom-cli <service> [resource...] <method> --help
   ```

   常见服务包括 `message`、`mail`、`doc`、`sheet`、`smartsheet`、`smartpage`、`calendar`、`meeting`、`todo`、`disk`、`contact` 和 `media`，部分版本使用 `msg`、`schedule` 等名称。以本机输出为准，只调用该版本实际提供的命令。

3. 查询优先使用结构化参数。仅当 `wecom-cli doc search --help` 明确支持以下参数时，才使用这个示例。

   ```bash
   wecom-cli doc search --json '{"keywords":["周报"],"limit":1}'
   ```

   该示例会读取真实文档；按用户实际关键词执行并限制为一条，只汇报摘要。可追加 `--dry-run` 做本地请求预览，但不会可靠校验 `--json` 的必填字段/类型，也不能验证远端授权；执行前需对照方法 schema 检查请求体。

   复杂方法先查看 `--schema`/`--doc`，不要凭旧版本参数猜调用体。

## 写操作和凭证边界

- 发消息、发送邮件、修改文档/表格、更新联系人、创建或取消会议/日程/待办都属于远端写操作；执行前展示组织身份、目标资源、收件人和变更摘要并请求确认。
- 资源 ID、收件人或方法 schema 不明确时先询问；不要从搜索结果中自动选择相似目标。
- 不要输出 `credentials.enc`、Bot Secret、Access Token、keyring 内容或完整请求体中的敏感字段。
- 分页或 NDJSON 输出先限制范围，避免将整份企业数据复制回对话。

## 完成报告

说明实际使用的 service/method、授权状态、结构化输出摘要和失败原因。未获确认的写操作只给出 schema 或待执行命令。
