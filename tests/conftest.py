"""测试公共部分：把 src 加进 sys.path，读 20 篇虚构文章。"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

ARTICLES = json.loads((ROOT / "data" / "articles.json").read_text(encoding="utf-8"))
BY_ID = {a["id"]: a for a in ARTICLES}
