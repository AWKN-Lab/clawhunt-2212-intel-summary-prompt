# 验收证据（#2212 · S5-INTEL-019）

实测环境：Python 3.12.3，pytest 9.2.0，纯标准库实现（除 pytest 外无第三方依赖）。

## AC 逐条

1. 20 篇虚构文章的摘要全部不超过 150 字并通过 JSON Schema 校验
   - `data/summaries.json`：20 篇，状态全为 ok，attempts 全为 1。
   - 摘要字数：最长 121 字，最短 65 字，全部 ≤ 150 字。
   - 测试：`tests/test_ac1_length_schema.py` 27 项（含逐篇 20 项）。
2. 输出含 URL 的结果被判为不合格并重试（有测试）
   - 含 URL 的摘要被 `validate_output` 判不合格；首调不合格、重试合法时
     status 为 ok 且 attempts 为 2；两次都不合格时 status 为 needs_human。
   - 测试：`tests/test_ac2_url_retry.py` 5 项。
3. sentence_refs 中的序号全部存在于原文句子列表（自动检查）
   - 20 篇摘要的 refs 逐条核对，全部落在 1..句子数内；序号 0、超范围、
     非整数、空列表均被判不合格。
   - 测试：`tests/test_ac3_refs.py` 25 项（含逐篇 20 项）。
4. 对没有 source_url 的条目调用时直接报错，不请求模型（有测试）
   - 缺失、空串、None 三种情况均 raise ValueError，模型调用次数为 0；
     有 source_url 时调用 1 次且结果带程序附加的 source_url。
   - 测试：`tests/test_ac4_no_source_url.py` 4 项。

## 测试与自测

- pytest：70 passed（见 evidence/pytest-20261127.log）
- 变异自证：MUTATION CHECK: PASS（见 evidence/mutation-20261127.log）
  - M1：URL 正则改成永不匹配 → test_ac2 4 项变红。
  - M2：MAX_ATTEMPTS 改成 1（取消重试）→ test_ac2 2 项变红。
  - M3：MAX_SUMMARY_CHARS 改成 100000 → test_ac1 1 项变红。
  - C 相：原文件 SHA256 未变，重跑 70 passed。
- 一键复跑：`bash setup.sh`，实测 SELFTEST: PASS（见 evidence/selftest-setup-sh-20261127.log）
- MANIFEST：`sha256sum -c MANIFEST.sha256` 全 OK（不含 MANIFEST 自身与自测输出日志，见 README）。

## 全新克隆验证

- 克隆目录：`~/.tmp-2212-clone-verify`（家目录临时目录，验完已删；未用 /tmp）。
- 克隆 HEAD：89406ca64a7c8e15bb3050d1bdfdcd336a5dc10a（与远端一致）。
- 全新克隆后 `bash setup.sh` 实测 SELFTEST: PASS（pytest 70 passed in 0.16s，
  MUTATION CHECK: PASS，MANIFEST 26/26 OK；见 2212-clone-verify-20261127.log）。
- 第二笔提交只改 ACCEPTANCE-EVIDENCE.md 本节与重算的 MANIFEST，本地重跑 SELFTEST: PASS。
