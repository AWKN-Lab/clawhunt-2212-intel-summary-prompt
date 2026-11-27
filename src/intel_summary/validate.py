"""摘要输出的后置校验：Schema + URL 禁令 + sentence_refs 存在性。

三条校验缺一不可，任一失败即判为不合格，由调用方决定重试或转人工。
"""

from __future__ import annotations

import re

from .schema import validate_against_schema

# 输出中出现 URL 即判为不合格：http(s) 链接、www 开头、常见域名后缀。
URL_PATTERN = re.compile(r"https?://|www\.|[A-Za-z0-9-]+\.(com|cn|net|org|io)\b")


def find_url(text: str) -> str | None:
    """在文本中找 URL，返回第一个匹配串，未找到返回 None。"""
    match = URL_PATTERN.search(text)
    return match.group(0) if match else None


def validate_output(result: object, sentence_count: int) -> list[str]:
    """校验一次模型输出，返回错误信息列表（为空即合格）。

    顺序：JSON Schema（含 150 字上限）→ URL 禁令 → sentence_refs 存在性。
    """
    errors = validate_against_schema(result)
    if not isinstance(result, dict):
        return errors
    summary = result.get("summary")
    if isinstance(summary, str):
        hit = find_url(summary)
        if hit:
            errors.append(f"summary contains URL: {hit!r}")
    applicable_to = result.get("applicable_to")
    if isinstance(applicable_to, str):
        hit = find_url(applicable_to)
        if hit:
            errors.append(f"applicable_to contains URL: {hit!r}")
    refs = result.get("sentence_refs")
    if isinstance(refs, list):
        for ref in refs:
            if isinstance(ref, int) and not isinstance(ref, bool):
                if ref > sentence_count:
                    errors.append(
                        f"sentence_refs item {ref} does not exist "
                        f"(only {sentence_count} sentences)"
                    )
    return errors
