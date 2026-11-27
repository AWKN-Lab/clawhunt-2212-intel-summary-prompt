"""AC1：20 篇虚构文章的摘要全部不超过 150 字并通过 JSON Schema 校验。"""

import json

import pytest

from conftest import ARTICLES, BY_ID, ROOT
from intel_summary.client import summarize_article
from intel_summary.mock_llm import mock_llm
from intel_summary.schema import MAX_SUMMARY_CHARS, validate_against_schema
from intel_summary.validate import validate_output


@pytest.mark.parametrize("article", ARTICLES, ids=[a["id"] for a in ARTICLES])
def test_each_article_summary_within_150_chars_and_schema_valid(article):
    outcome = summarize_article(article, mock_llm)
    assert outcome["status"] == "ok", outcome
    result = outcome["result"]
    assert len(result["summary"]) <= MAX_SUMMARY_CHARS
    assert validate_against_schema(
        {k: result[k] for k in ("summary", "sentence_refs", "applicable_to")}
    ) == []
    assert validate_output(
        {k: result[k] for k in ("summary", "sentence_refs", "applicable_to")},
        len(article["sentences"]),
    ) == []


def test_summaries_json_has_20_ok_results():
    summaries = json.loads((ROOT / "data" / "summaries.json").read_text(encoding="utf-8"))
    assert len(summaries) == 20
    assert [s["article_id"] for s in summaries] == [a["id"] for a in ARTICLES]
    for entry in summaries:
        assert entry["status"] == "ok"
        assert entry["attempts"] == 1
        assert len(entry["result"]["summary"]) <= 150
        assert entry["result"]["source_url"] == BY_ID[entry["article_id"]]["source_url"]


def test_summary_of_151_chars_is_invalid():
    article = ARTICLES[0]
    bad = {
        "summary": "虚" * 151,
        "sentence_refs": [1],
        "applicable_to": "适用于会员企业",
    }
    errors = validate_output(bad, len(article["sentences"]))
    assert any("150" in e for e in errors)


def test_summary_of_exactly_150_chars_is_valid():
    article = ARTICLES[0]
    ok = {
        "summary": "虚" * 150,
        "sentence_refs": [1],
        "applicable_to": "适用于会员企业",
    }
    assert validate_output(ok, len(article["sentences"])) == []


def test_missing_field_fails_schema():
    bad = {"summary": "摘要", "sentence_refs": [1]}
    assert any("applicable_to" in e for e in validate_against_schema(bad))


def test_extra_field_fails_schema():
    bad = {
        "summary": "摘要",
        "sentence_refs": [1],
        "applicable_to": "适用于会员企业",
        "source_url": "https://example.invalid/news/A01",
    }
    assert any("unexpected" in e for e in validate_against_schema(bad))


def test_applicable_to_over_60_chars_is_invalid():
    article = ARTICLES[0]
    bad = {
        "summary": "摘要",
        "sentence_refs": [1],
        "applicable_to": "适" * 61,
    }
    errors = validate_output(bad, len(article["sentences"]))
    assert any("60" in e for e in errors)


def test_non_object_output_is_invalid():
    assert validate_against_schema("not a dict") == ["output is not a JSON object"]
