---
name: pdfcraft-harness
description: 用户在 PrintCraft 插件内需要多阶段 PDF 编排、任务状态与产物展示、UNKNOWN 对账或定向修订时使用；薄适配上游六项技能和版本化协议，不重写原生执行器。适合核对任务版本、回执与输出路径，尤其要避免见到成功回执就忽略文件缺失。
license: Apache-2.0
---

# PdfCraft 插件编排（PrintCraft 运行时）

## 快速开始

- “帮我核对昨天那次合并的回执和文件，先别重跑。”
- “只检查PDF 任务续接所需的任务版本、回执与输出路径，先给我缺项清单。”
- “帮我复核PDF 任务续接，重点排查是否见到成功回执就忽略文件缺失，按证据逐项说明。”

## 能力边界说明

文档经办人什么时候用本技能？需要PDF 任务续接时，个人直接说目标。团队可补充偏好（按步骤显示状态）、保留项和复核人代号。

- **擅长**　检查任务版本、制定PDF 任务续接步骤、复核输出路径。
- **需补材料**　任务版本不明时给样本或说明；回执有歧义时给范围；输出路径未定时先给方案。
- **不适用**　认定文件或签名的法律效力，请请有权限的签发方按原文件核验。不绕过版本校验，改查来源；不替换未知旧目录，改用独立目录。

**禁止行为与隐私**　最小权限。证件号、签名及隐藏文本用代号替换。不上传日志原文，去掉本机绝对路径、凭据和私有文件名。禁止猜测数据或编造成功。

## 工作流

### Step 1　确认意图
核对宿主加载路径和锁定版本，先给可执行项与待确认项。
### Step 2　检查输入
核对物理页序、阅读标签和目标页段。信息不足先按只读假设列方案，再问会改变结果的缺项。
### Step 3　安排顺序
多项任务先保全原件及未选页的内容和方向，再处理影响判断的输入，最后调整偏好。
### Step 4　按下文操作
先只读核实运行位置和状态，获准后仅处理已确定的缺项。
### Step 5　验证结果
只读请求只汇报观测。实际执行后，逐项回读状态，区分工具可用、实际调用和产物验收。说明判断依据，缺证据标待核。

## 具体操作

将 PLUGIN_ROOT 设为宿主实际加载的插件目录；不要使用开发工作区路径。
一般任务使用 **pdfcraft-use**，环境使用 **pdfcraft-cli-setup**，检查使用 **pdfcraft-cli-inspect**，页面处理使用 **pdfcraft-cli-pages**，批处理和恢复使用 **pdfcraft-cli-automation**，专项工具使用 **pdfcraft-cli**。用户显式指定时直接进入该技能，不强制经过 Harness。

```bash
python3 -I -B "$PLUGIN_ROOT/skills/pdfcraft-harness/scripts/harness.py" route pages
python3 -I -B "$PLUGIN_ROOT/skills/pdfcraft-harness/scripts/harness.py" delegate status "$TASK_DIR/receipt.json"
python3 -I -B "$PLUGIN_ROOT/skills/pdfcraft-harness/scripts/harness.py" show "$TASK_DIR/receipt.json"
```

公开 delegate 支持 list/describe/check/run/status/reconcile/verify，参数原样按 argv 交给包内上游公开入口。执行由上游负责，本 Harness 不直接调用二进制或实现重试。

消费 pdfcraft.execution/1、pdfcraft.verification/1 和独立 pdfcraft.ocr/1；未知/缺失协议拒绝。STARTED、UNKNOWN、部分失败只能只读对账；零退出仍待产物与视觉验收。不用换 runId 绕过恢复约束，doc ID 不能跨进程复用。

复用既有授权；仅新增原件覆盖、真实打印或外部范围才确定新授权。候选摘要或规则变化使旧审阅失效。定向修订创建独立候选和验收请求，不自动重放整条链、不无限循环。

单个上游技能独立安装：`npx skills add full-aigc-skills/pdfcraft-skills --skill <技能名>`。本插件已带完整快照，安装后不需要技能源仓库。

跨插件文件先经 `harness.py delegate handoff "$HANDOFF_JSON" --producer-version "$EXPECTED_ARTCRAFT_VERSION"` 只读核验，再按已授权范围登记 PDF 输入；兼容版本从已确认生产者配置取得。核验不会自动运行 PDF 编辑。


显式中文 OCR：意图 `ocr` 路由 pdfcraft-use，契约见包内该技能 references/ocr.md。使用下列薄入口，参数与上游 ocr.py 相同，不经 commands.py：

```bash
python3 -I -B "$PLUGIN_ROOT/skills/pdfcraft-harness/scripts/harness.py" ocr diagnose --backend tesseract --language chi_sim --tesseract "$TESSERACT" --tessdata-dir "$TESSDATA_DIR" > "$BACKEND_LOCK"
python3 -I -B "$PLUGIN_ROOT/skills/pdfcraft-harness/scripts/harness.py" ocr run --backend tesseract --language chi_sim --backend-lock "$BACKEND_LOCK" --input "$ORIGINAL_PDF" --output-dir "$NEW_TASK_DIR" --runtime-home "$RUNTIME_DIR" --rasterize
python3 -I -B "$PLUGIN_ROOT/skills/pdfcraft-harness/scripts/harness.py" show "$NEW_TASK_DIR/receipt.json"
```

该路径须显式授权栅格化新副本；不保留原签名/表单等语义，不安装外部依赖。外部 OCR 回执只读查看与检查实际产物，不交给 commands.py reconcile。show 永不把外部 OCR 提升为 VERIFIED/completeAcceptance。原生中文仍不支持；简繁 TXT 识别与图像检查不代表 PDF 阅读顺序、长句搜索或 GUI 阅读器通过。实际有原生字序/搜索限制，保持待审阅，按业务要求核对。

## Gotchas（常见误区）

1. **范围不清**　先答“暂按只读处理，缺少任务版本，请给脱敏样本或可访问位置”。不要只贴报错。
2. **见到成功回执就忽略文件缺失**　先核对输出存在性、页数与来源顺序。
3. **只凭缩略图确认文字层正确**　比对渲染与文本提取，扫描页单独标记。
4. **中途断开**　保留现场，先核对安装目录、版本与回执，无法定位时标记未知。
5. **只看成功提示**　先核实输出路径，再给环境、已核操作和未决步骤。

## FAQ

**哪些信息必须先定？** 先确认任务版本、回执与输出路径。只要建议时可用虚构例子。
**能改默认值吗？** 可以指定按步骤显示状态，和原要求冲突时先并列差异。
**最容易错在哪？** 见到成功回执就忽略文件缺失。先核对输出存在性、页数与来源顺序。
**如何独立检查？** 比对渲染与文本提取，扫描页单独标记。
**超时能再来一次吗？** 保留现场，先核对安装目录、版本与回执，无法定位时标记未知。
**团队交接看什么？** 交付环境、已核操作和未决步骤。本例逐项核对是否满足“输入、任务版本与文件对应，状态未知时给出核对清单”。

遇到误用读[反例与修正](references/anti-patterns.md)，遇到缺项、冲突或交接读[进阶问答](references/faq-deep.md)。 试跑前可先看[带预期结果的请求](examples/review.json)。
