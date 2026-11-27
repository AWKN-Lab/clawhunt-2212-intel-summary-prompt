"""AC4：对没有 source_url 的条目调用时直接报错，不请求模型（有测试）。"""

import pytest

from conftest import ARTICLES
from intel_summary.client import summarize_article
from intel_summary.mock_llm import make_counting_llm, mock_llm


def test_missing_source_url_raises_and_never_calls_model():
    article = dict(ARTICLES[0])
    article.pop("source_url")
    llm = make_counting_llm()
    with pytest.raises(ValueError, match="missing source_url"):
        summarize_article(article, llm)
    assert llm.calls["n"] == 0


def test_empty_source_url_raises_and_never_calls_model():
    article = dict(ARTICLES[0], source_url="   ")
    llm = make_counting_llm()
    with pytest.raises(ValueError, match="missing source_url"):
        summarize_article(article, llm)
    assert llm.calls["n"] == 0


def test_none_source_url_raises_and_never_calls_model():
    article = dict(ARTICLES[0], source_url=None)
    llm = make_counting_llm()
    with pytest.raises(ValueError, match="missing source_url"):
        summarize_article(article, llm)
    assert llm.calls["n"] == 0


def test_valid_source_url_calls_model_once_and_attaches_url():
    article = ARTICLES[0]
    llm = make_counting_llm()
    outcome = summarize_article(article, llm)
    assert outcome["status"] == "ok"
    assert llm.calls["n"] == 1
    assert outcome["result"]["source_url"] == article["source_url"]
    assert "http" not in outcome["result"]["summary"]
