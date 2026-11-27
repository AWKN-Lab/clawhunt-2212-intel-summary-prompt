# clawhunt-2212-intel-summary-prompt

ClawHunt #2212（S5-INTEL-019）最小可验证样品：会员空间平台 · 附原文链接的 150 字情报摘要提示词。

提示词 `intel.summary.v1` 与调用代码、JSON Schema、20 篇虚构文章的摘要结果、单元测试。

## 一键复跑

```bash
bash setup.sh
```

预期输出末尾为 `SELFTEST: PASS`。自测分四步：生成 20 篇摘要结果、
pytest、变异自证、MANIFEST 核验；任一步失败即退出非零。

环境：Python >= 3.11；测试依赖只有 pytest（`requirements.txt`），
找不到可用 pytest 时 `setup.sh` 会建本地 `.venv` 安装。

## 结构

```text
prompts/intel.summary.v1.md   提示词：3 条虚构 few-shot 示例
src/intel_summary/
  schema.py                   JSON Schema（纯标准库手写校验器）
  validate.py                 后置校验：Schema + URL 禁令 + refs 存在性
  client.py                   调用：无 source_url 直接报错；失败重试 1 次；仍不合格转人工
  mock_llm.py                 确定性抽取式 mock（不调真实模型）
data/articles.json            20 篇虚构文章（标题、发布机构、发布日期、带序号的脱敏正文）
data/summaries.json           20 篇摘要结果（由 scripts/generate_summaries.py 生成）
scripts/
  generate_summaries.py       生成 data/summaries.json 与 examples/summary-A01.md
  mutation_check.py           变异自证：M1/M2/M3 各应让对应测试变红
  make_manifest.py            重算 MANIFEST.sha256
tests/                        70 项：AC1 27、AC2 5、AC3 25、AC4 4、提示词 9
examples/summary-A01.md       首篇文章的输入与输出样例
evidence/                     原始测试与自测日志
```

## 规则（提示词与代码共同执行）

- 只写原文中有的事实，不加评价、建议与推断；数字、金额、比例、日期照抄原文写法，不换算、不求和，AI 不计算任何金额。
- 不写联系人与电话。
- 原文链接由程序从 `source_url` 附加，模型不输出任何 URL；输出中出现 URL 即判为不合格。
- 摘要不超过 150 字；`sentence_refs` 引用不存在的序号时自动重试 1 次，仍不合格标记 `needs_human`。
- 没有有效 `source_url` 的条目不调用本提示词：调用前直接报错，不请求模型。
- 输出作为 L1 草稿进入复核队列，经员工核对与主管审批后才可进入简报，不得直接对外发送；调用前经统一脱敏入口（本样品只用虚构数据，不接真实脱敏入口）。

## 交付物对照

- 提示词文件：`prompts/intel.summary.v1.md`
- 调用与后置校验代码：`src/intel_summary/client.py`、`validate.py`
- JSON Schema：`src/intel_summary/schema.py`（`SUMMARY_SCHEMA`）
- 20 篇虚构文章的摘要结果：`data/summaries.json`
- 单元测试：`tests/`（70 项）
- README：本文件

## MANIFEST 说明

`MANIFEST.sha256` 覆盖全部入仓文件，但不含两项：`MANIFEST.sha256` 自身，
以及自测输出日志 `evidence/selftest-setup-sh-20261127.log`——后者是自测的
输出文件，写入即改变自身哈希，无法列入清单自证。其余证据日志照常进清单。

## 数据与保密

全部样例与评测数据均为虚构（`example.invalid` 域名、虚构机构名），
不出现客户名称与任何真实个人信息或企业信息。
