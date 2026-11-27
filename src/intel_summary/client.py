"""调用代码：渲染提示词、调模型、后置校验、失败重试 1 次、仍不合格转人工。

关键门禁（写在函数最前面，模型调用之前）：
没有有效 source_url 的条目直接报错，不请求模型。
原文链接由程序从 source_url 附加，模型不输出任何 URL。
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from .validate import validate_output

PROMPT_PATH = Path(__file__).resolve().parents[2] / "prompts" / "intel.summary.v1.md"
MAX_ATTEMPTS = 2  # 首次 + 自动重试 1 次


def render_prompt(template: str, article: dict[str, Any]) -> str:
    """把文章填进提示词模板。{sentences} 展开为带序号的脱敏正文行。"""
    numbered = "\n".join(
        f"[{i}] {sentence}" for i, sentence in enumerate(article["sentences"], start=1)
    )
    return (
        template.replace("{title}", article["title"])
        .replace("{publisher}", article["publisher"])
        .replace("{publish_date}", article["publish_date"])
        .replace("{sentences}", numbered)
    )


def load_prompt_template() -> str:
    """读提示词文件 intel.summary.v1。"""
    return PROMPT_PATH.read_text(encoding="utf-8")


def attach_source_url(result: dict[str, Any], source_url: str) -> dict[str, Any]:
    """原文链接由程序附加，不由模型输出。返回带 source_url 的副本。"""
    out = dict(result)
    out["source_url"] = source_url
    return out


def summarize_article(
    article: dict[str, Any],
    llm_callable: Callable[[dict[str, Any], str], dict[str, Any]],
    template: str | None = None,
) -> dict[str, Any]:
    """对一篇文章生成摘要。

    返回：
      {"status": "ok", "attempts": n, "result": {...含 source_url...}}
      或 {"status": "needs_human", "attempts": 2, "result": {...}, "errors": [...]}
    没有有效 source_url 时直接 raise ValueError，不调用 llm_callable。
    """
    source_url = (article.get("source_url") or "").strip()
    if not source_url:
        raise ValueError(
            f"missing source_url for article {article.get('id', '?')}: "
            "refusing to call model"
        )
    prompt = render_prompt(template or load_prompt_template(), article)
    sentence_count = len(article["sentences"])
    last_result: dict[str, Any] | None = None
    last_errors: list[str] = []
    for attempt in range(1, MAX_ATTEMPTS + 1):
        result = llm_callable(article, prompt)
        last_result = result
        last_errors = validate_output(result, sentence_count)
        if not last_errors:
            return {
                "status": "ok",
                "attempts": attempt,
                "result": attach_source_url(result, source_url),
            }
    return {
        "status": "needs_human",
        "attempts": MAX_ATTEMPTS,
        "result": attach_source_url(last_result or {}, source_url),
        "errors": last_errors,
    }
