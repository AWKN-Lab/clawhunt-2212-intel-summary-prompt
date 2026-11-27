"""确定性 mock 模型：只做抽取式摘要，不调任何真实模型接口。

行为：按顺序取原文句子拼成摘要，加下一句会超过 150 字就停；
sentence_refs 为实际用到的句子序号（1 起）；applicable_to 照抄
文章自带的适用对象字段。数字、金额、比例、日期均为原文原句，
不换算、不求和、不加评价与推断，不输出 URL。
"""

from __future__ import annotations

from typing import Any

from .schema import MAX_SUMMARY_CHARS


def mock_llm(article: dict[str, Any], prompt: str) -> dict[str, Any]:
    """抽取式 mock：返回符合 Schema 的合法摘要。"""
    summary = ""
    refs: list[int] = []
    for i, sentence in enumerate(article["sentences"], start=1):
        candidate = sentence if not summary else summary + sentence
        if len(candidate) > MAX_SUMMARY_CHARS:
            break
        summary = candidate
        refs.append(i)
    if not summary:  # 单句就超 150 字时截断首句，序号仍有效
        summary = article["sentences"][0][:MAX_SUMMARY_CHARS]
        refs = [1]
    return {
        "summary": summary,
        "sentence_refs": refs,
        "applicable_to": article["applicable_to"],
    }


def make_flaky_llm(bad_first: dict[str, Any]):
    """首调返回给定的不合格输出、重试返回合法输出的 mock（测重试用）。"""
    calls = {"n": 0}

    def _llm(article: dict[str, Any], prompt: str) -> dict[str, Any]:
        calls["n"] += 1
        if calls["n"] == 1:
            return dict(bad_first)
        return mock_llm(article, prompt)

    _llm.calls = calls  # type: ignore[attr-defined]
    return _llm


def make_counting_llm():
    """记录调用次数的 mock（测无 source_url 时不请求模型用）。"""

    calls = {"n": 0}

    def _llm(article: dict[str, Any], prompt: str) -> dict[str, Any]:
        calls["n"] += 1
        return mock_llm(article, prompt)

    _llm.calls = calls  # type: ignore[attr-defined]
    return _llm
