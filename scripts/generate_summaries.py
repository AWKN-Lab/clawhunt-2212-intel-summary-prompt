"""生成 20 篇虚构文章的摘要结果：data/summaries.json。

用确定性 mock 模型逐篇调用 summarize_article，全部应为 ok；
任一篇 needs_human 即报错退出。另写一份人类可读样例
examples/summary-A01.md（首篇文章的输入与输出）。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from intel_summary.client import summarize_article  # noqa: E402
from intel_summary.mock_llm import mock_llm  # noqa: E402


def main() -> int:
    articles = json.loads((ROOT / "data" / "articles.json").read_text(encoding="utf-8"))
    summaries = []
    for article in articles:
        outcome = summarize_article(article, mock_llm)
        if outcome["status"] != "ok":
            print(
                f"ERROR: {article['id']} status={outcome['status']} "
                f"errors={outcome.get('errors')}",
                file=sys.stderr,
            )
            return 1
        summaries.append(
            {
                "article_id": article["id"],
                "title": article["title"],
                "publisher": article["publisher"],
                "publish_date": article["publish_date"],
                "source_url": article["source_url"],
                "attempts": outcome["attempts"],
                "status": outcome["status"],
                "result": outcome["result"],
            }
        )
    out_path = ROOT / "data" / "summaries.json"
    out_path.write_text(
        json.dumps(summaries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote {out_path} ({len(summaries)} summaries, all ok)")

    first = articles[0]
    first_result = summaries[0]["result"]
    example = (
        f"# 样例摘要：{first['title']}\n\n"
        f"- 发布机构：{first['publisher']}\n"
        f"- 发布日期：{first['publish_date']}\n"
        f"- 原文链接：{first['source_url']}（由程序附加，模型不输出 URL）\n\n"
        "## 脱敏正文（带句子序号）\n\n"
        + "\n".join(f"[{i}] {s}" for i, s in enumerate(first["sentences"], start=1))
        + "\n\n## 摘要输出（intel.summary.v1，"
        f"{len(first_result['summary'])} 字）\n\n"
        f"{first_result['summary']}\n\n"
        f"- sentence_refs：{first_result['sentence_refs']}\n"
        f"- applicable_to：{first_result['applicable_to']}\n"
    )
    (ROOT / "examples" / "summary-A01.md").write_text(example, encoding="utf-8")
    print("wrote examples/summary-A01.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
