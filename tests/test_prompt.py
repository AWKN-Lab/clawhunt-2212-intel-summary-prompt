"""提示词文件 intel.summary.v1 的内容检查。"""

from conftest import ROOT

TEMPLATE = (ROOT / "prompts" / "intel.summary.v1.md").read_text(encoding="utf-8")


def test_prompt_declares_version():
    assert "intel.summary.v1" in TEMPLATE


def test_prompt_has_three_few_shot_examples():
    assert TEMPLATE.count("## few-shot 示例") == 3


def test_prompt_limits_summary_to_150_chars():
    assert "150" in TEMPLATE
    assert "不超过 150 字" in TEMPLATE


def test_prompt_forbids_model_output_url():
    assert "模型不输出任何 URL" in TEMPLATE
    assert "输出中出现 URL 即判为不合格" in TEMPLATE


def test_prompt_requires_sentence_refs():
    assert "sentence_refs" in TEMPLATE
    assert "原文句子序号" in TEMPLATE


def test_prompt_forbids_evaluation_suggestion_inference():
    assert "不加评价、建议与推断" in TEMPLATE


def test_prompt_requires_verbatim_numbers():
    assert "照抄原文写法" in TEMPLATE
    assert "不换算" in TEMPLATE


def test_prompt_forbids_contacts():
    assert "不写联系人与电话" in TEMPLATE


def test_prompt_output_is_json_only_with_three_keys():
    assert '"summary"' in TEMPLATE
    assert '"sentence_refs"' in TEMPLATE
    assert '"applicable_to"' in TEMPLATE
    assert "只能是 JSON" in TEMPLATE
