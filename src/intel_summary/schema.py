"""摘要输出的 JSON Schema 与纯标准库校验器。

只用标准库，不依赖第三方 jsonschema 包：校验逻辑手写，
与 SUMMARY_SCHEMA 的字段一一对应，便于测试逐条覆盖。
"""

from __future__ import annotations

MAX_SUMMARY_CHARS = 150
MAX_APPLICABLE_TO_CHARS = 60

SUMMARY_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "IntelSummaryV1",
    "type": "object",
    "required": ["summary", "sentence_refs", "applicable_to"],
    "additionalProperties": False,
    "properties": {
        "summary": {
            "type": "string",
            "minLength": 1,
            "maxLength": MAX_SUMMARY_CHARS,
            "description": "摘要，不超过 150 字",
        },
        "sentence_refs": {
            "type": "array",
            "minItems": 1,
            "items": {"type": "integer", "minimum": 1},
            "description": "摘要每一句对应的原文句子序号（1 起）",
        },
        "applicable_to": {
            "type": "string",
            "minLength": 1,
            "maxLength": MAX_APPLICABLE_TO_CHARS,
            "description": "适用对象，不超过 60 字",
        },
    },
}


def validate_against_schema(result: object) -> list[str]:
    """按 SUMMARY_SCHEMA 校验 result，返回错误信息列表（为空即通过）。"""
    errors: list[str] = []
    if not isinstance(result, dict):
        return ["output is not a JSON object"]
    for key in SUMMARY_SCHEMA["required"]:
        if key not in result:
            errors.append(f"missing required field: {key}")
    extra = sorted(set(result) - set(SUMMARY_SCHEMA["required"]))
    if extra:
        errors.append(f"unexpected fields: {extra}")
    summary = result.get("summary")
    if "summary" in result:
        if not isinstance(summary, str):
            errors.append("summary must be a string")
        elif len(summary) == 0:
            errors.append("summary must not be empty")
        elif len(summary) > MAX_SUMMARY_CHARS:
            errors.append(
                f"summary is {len(summary)} chars, exceeds {MAX_SUMMARY_CHARS}"
            )
    refs = result.get("sentence_refs")
    if "sentence_refs" in result:
        if not isinstance(refs, list):
            errors.append("sentence_refs must be an array")
        elif len(refs) == 0:
            errors.append("sentence_refs must not be empty")
        else:
            for ref in refs:
                if isinstance(ref, bool) or not isinstance(ref, int):
                    errors.append(f"sentence_refs item is not an integer: {ref!r}")
                elif ref < 1:
                    errors.append(f"sentence_refs item below 1: {ref}")
    applicable_to = result.get("applicable_to")
    if "applicable_to" in result:
        if not isinstance(applicable_to, str):
            errors.append("applicable_to must be a string")
        elif len(applicable_to) == 0:
            errors.append("applicable_to must not be empty")
        elif len(applicable_to) > MAX_APPLICABLE_TO_CHARS:
            errors.append(
                f"applicable_to is {len(applicable_to)} chars, "
                f"exceeds {MAX_APPLICABLE_TO_CHARS}"
            )
    return errors
