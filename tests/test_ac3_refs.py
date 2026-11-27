"""AC3：sentence_refs 中的序号全部存在于原文句子列表（自动检查）。"""

import pytest

from conftest import ARTICLES
from intel_summary.client import summarize_article
from intel_summary.mock_llm import mock_llm
from intel_summary.validate import validate_output


@pytest.mark.parametrize("article", ARTICLES, ids=[a["id"] for a in ARTICLES])
def test_each_article_refs_all_exist(article):
    outcome = summarize_article(article, mock_llm)
    assert outcome["status"] == "ok"
    for ref in outcome["result"]["sentence_refs"]:
        assert 1 <= ref <= len(article["sentences"])


def test_ref_beyond_sentence_count_is_invalid():
    article = ARTICLES[0]  # 4 句
    bad = {"summary": "摘要", "sentence_refs": [5], "applicable_to": "适用于会员企业"}
    errors = validate_output(bad, len(article["sentences"]))
    assert any("does not exist" in e for e in errors)


def test_ref_zero_is_invalid():
    article = ARTICLES[0]
    bad = {"summary": "摘要", "sentence_refs": [0], "applicable_to": "适用于会员企业"}
    errors = validate_output(bad, len(article["sentences"]))
    assert errors != []


def test_ref_non_integer_is_invalid():
    article = ARTICLES[0]
    bad = {"summary": "摘要", "sentence_refs": ["1"], "applicable_to": "适用于会员企业"}
    errors = validate_output(bad, len(article["sentences"]))
    assert any("integer" in e for e in errors)


def test_empty_refs_is_invalid():
    article = ARTICLES[0]
    bad = {"summary": "摘要", "sentence_refs": [], "applicable_to": "适用于会员企业"}
    errors = validate_output(bad, len(article["sentences"]))
    assert any("must not be empty" in e for e in errors)


def test_bad_ref_retries_then_needs_human():
    article = ARTICLES[0]

    def always_bad_ref(_article, _prompt):
        return {"summary": "摘要", "sentence_refs": [99], "applicable_to": "适用于会员企业"}

    outcome = summarize_article(article, always_bad_ref)
    assert outcome["status"] == "needs_human"
    assert outcome["attempts"] == 2
