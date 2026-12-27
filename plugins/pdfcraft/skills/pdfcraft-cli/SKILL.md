---
name: pdfcraft-cli
description: 用 PdfCraft 命令行（原生程序名 PrintCraft）查询可用命令、列出 PDF 书签或核对工具参数时使用。也负责表单、签名、脱敏和 PDF/A 专项命令，先检查已安装版本与实际 Schema，避免套用开发版参数。
license: Apache-2.0
---

# 原生工具契约

## 快速开始

- “查下这台机器能不能列出 PDF 书签，只查参数。”
- “只检查PDF 命令查询所需的运行版本、目标操作与输入类型，先给我缺项清单。”
- “帮我复核PDF 命令查询，重点排查是否把开发版接口套在固定版上，按证据逐项说明。”

## 能力边界说明

文档经办人什么时候用本技能？需要PDF 命令查询时，个人直接说目标。团队可补充偏好（只要只读命令）、保留项和复核人代号。

- **擅长**　检查运行版本、制定PDF 命令查询步骤、复核输入类型。
- **需补材料**　运行版本不明时给样本或说明；目标操作有歧义时给范围；输入类型未定时先给方案。
- **不适用**　认定文件或签名的法律效力，请请有权限的签发方按原文件核验。不覆盖未确认原件，改用副本；不代发成品，改交本地预览。

**禁止行为与隐私**　最小权限。证件号、签名及隐藏文本用代号替换。不上传源文件，不记录凭据或无关原文。共享前复查隐藏内容。禁止猜测数据或编造成功。

## 工作流

### Step 1　确认意图
有现成素材先检查，问做法时只给步骤，要求实作时核对工具与写入范围。
### Step 2　检查输入
核对物理页序、阅读标签和目标页段。信息不足先按只读假设列方案，再问会改变结果的缺项。
### Step 3　安排顺序
多项任务先保全原件及未选页的内容和方向，再处理影响判断的输入，最后调整偏好。
### Step 4　按下文操作
只检查时保持只读。需要改动时先确认范围，另存副本后做最小变更。
### Step 5　验证结果
只读请求只汇报观测。实际执行后，另存新文件，用独立阅读器复核相关页。说明判断依据，缺证据标待核。

## 具体操作

先 list/describe 获取真实 Schema；专项操作分别验收，不从工具存在推断功能已通过。

受控开发预发布。Python 3.11+；固定发行 printcraft-cli 0.2.1，仅 macOS arm64 锁已验证。入口保持 printcraft，不把 research 的 PdfCraft 新接口当成当前发行能力。

将 `SKILL_DIR` 设置为宿主实际加载的本文件目录。所有脚本和引用都随本技能分发，不依赖兄弟目录；运行时放在独立用户数据目录。

```bash
python3 -I -B "$SKILL_DIR/scripts/bootstrap.py" --diagnose
# 仅已有安装授权时：
python3 -I -B "$SKILL_DIR/scripts/bootstrap.py" --runtime-home "$RUNTIME_DIR"
python3 -I -B "$SKILL_DIR/scripts/commands.py" list --runtime-home "$RUNTIME_DIR"
python3 -I -B "$SKILL_DIR/scripts/commands.py" describe doc_open --runtime-home "$RUNTIME_DIR"
```

查询用的 `commands.py list`、`describe` 与 `check` 只使用已校验的运行时。缺少运行时时返回状态，使用 `--catalog` 可查询明确提供的离线目录。 `--runtime-home` 指运行时根目录，例如 `~/.local/share/craft-runtimes`。显式安装时，`--archive` 可指定离线固定 ZIP，仍验证全部摘要；不修改 PATH。`cli.py -- tools` 首用可能安装，不能称为只读安装诊断。

计划格式：`{"domain":"printcraft","steps":[{"command":"实际工具名","params":{}}]}`。先查 Schema 再填参数。

```bash
python3 -I -B "$SKILL_DIR/scripts/commands.py" check "$PLAN" --runtime-home "$RUNTIME_DIR"
python3 -I -B "$SKILL_DIR/scripts/commands.py" run "$PLAN" --output "$NEW_TASK_DIR" --expect "$OUTPUTS" --input "$ORIGINAL_PDF" --runtime-home "$RUNTIME_DIR"
python3 -I -B "$SKILL_DIR/scripts/commands.py" status "$NEW_TASK_DIR/receipt.json"
python3 -I -B "$SKILL_DIR/scripts/commands.py" reconcile "$NEW_TASK_DIR/receipt.json"
python3 -I -B "$SKILL_DIR/scripts/commands.py" verify "$VERIFY_REQUEST" --runtime-home "$RUNTIME_DIR"
```

输出目录必须全新；runId 只用于追踪，不保证 exactly-once。已执行/结果不明的任务不能通过换目录或 runId 重放。只读对账不启动原生编辑。旧/损坏回执拒绝恢复，保留原件调查。

显式 `--input` 登记需保护的文件或目录，执行前后检测摘要；参数中未登记的路径不受该检查覆盖，这不是沙箱。优先编辑工作副本；现有用户授权直接复用，仅新增加原件覆盖、真实打印或超出输出范围时重新确定授权。原生过程可能写文件、联网或使用系统资源。

零退出只到 REVIEW_REQUIRED。必须检查显式清单、大小/摘要、新进程重开、逐页文本与几何，再完成当前摘要绑定的视觉审阅。未知或部分结果不自动重放；不自动循环修订。表单、脱敏、签名、PDF/A、OCR 分别记录验收状态。

秘密字段包含 password/passwd/secret/token/api_key/credential；公开回执脱敏，私有执行材料权限 0600，结束后清理。避免把秘密放进文件名或不相关普通字段。任务目录仍可能含敏感 PDF，应由用户按保留策略清理。

中文扫描识别：显式可选 Tesseract 后端见 [中文 OCR 契约](references/ocr.md)。原生 0.2.1 仍只有英语；该路径生成栅格化新副本，先核实输出策略及后端身份。

详见 [契约与边界](references/contracts.md)、[成功/失败/拒绝案例](examples/scenarios.md)。

路由：一般任务 **pdfcraft-use**；环境 **pdfcraft-cli-setup**；检查 **pdfcraft-cli-inspect**；页面 **pdfcraft-cli-pages**；批处理恢复 **pdfcraft-cli-automation**；专项契约 **pdfcraft-cli**。若需要其他技能，按名称安装：`npx skills add full-aigc-skills/pdfcraft-skills --skill <技能名>`。

## Gotchas（常见误区）

1. **范围不清**　先答“暂按只读处理，缺少运行版本，请给脱敏样本或可访问位置”。不要只贴报错。
2. **把开发版接口套在固定版上**　按本机目录核对标识，区分 PdfCraft 包名和 printcraft 工具名。
3. **只凭缩略图确认文字层正确**　比对渲染与文本提取，扫描页单独标记。
4. **中途断开**　先查当前状态、输出和最后保存点。无法判断时标记结果未知，不自动重放。
5. **只看成功提示**　先核实输入类型，再给处理范围、可复核位置和未完成项。

## FAQ

**哪些信息必须先定？** 先确认运行版本、目标操作与输入类型。只要建议时可用虚构例子。
**能改默认值吗？** 可以指定只要只读命令，和原要求冲突时先并列差异。
**最容易错在哪？** 把开发版接口套在固定版上。按本机目录核对标识，区分 PdfCraft 包名和 printcraft 工具名。
**如何独立检查？** 比对渲染与文本提取，扫描页单独标记。
**超时能再来一次吗？** 先查当前状态、输出和最后保存点。无法判断时标记结果未知，不自动重放。
**团队交接看什么？** 交付处理范围、可复核位置和未完成项。本例逐项核对是否满足“返回当前可用的命令和参数，未改动文档”。

遇到误用读[反例与修正](references/anti-patterns.md)，遇到缺项、冲突或交接读[进阶问答](references/faq-deep.md)。 试跑前可先看[带预期结果的请求](examples/review.json)。
