"""AC2：输出含 URL 的结果被判为不合格并重试（有测试）。"""

from conftest import ARTICLES
from intel_summary.client import summarize_article
from intel_summary.mock_llm import make_flaky_llm, mock_llm
from intel_summary.validate import validate_output


def _url_output(article):
    return {
        "summary": "虚构市补贴开始申报，详情见 https://example.invalid/news/A01",
        "sentence_refs": [1],
        "applicable_to": "适用于会员企业",
    }


def test_summary_with_url_is_invalid():
    article = ARTICLES[0]
    errors = validate_output(_url_output(article), len(article["sentences"]))
    assert any("URL" in e for e in errors)


def test_applicable_to_with_url_is_invalid():
    article = ARTICLES[0]
    bad = {
        "summary": "摘要",
        "sentence_refs": [1],
        "applicable_to": "见 www.example.invalid",
    }
    errors = validate_output(bad, len(article["sentences"]))
    assert any("URL" in e for e in errors)


def test_url_output_retries_once_then_succeeds():
    article = ARTICLES[0]
    llm = make_flaky_llm(_url_output(article))
    outcome = summarize_article(article, llm)
    assert outcome["status"] == "ok"
    assert outcome["attempts"] == 2
    assert llm.calls["n"] == 2
    assert "http" not in outcome["result"]["summary"]


def test_always_url_output_becomes_needs_human_after_two_attempts():
    article = ARTICLES[0]

    def always_bad(_article, _prompt):
        return _url_output(article)

    outcome = summarize_article(article, always_bad)
    assert outcome["status"] == "needs_human"
    assert outcome["attempts"] == 2
    assert any("URL" in e for e in outcome["errors"])


def test_clean_output_does_not_retry():
    article = ARTICLES[0]
    outcome = summarize_article(article, mock_llm)
    assert outcome["status"] == "ok"
    assert outcome["attempts"] == 1
