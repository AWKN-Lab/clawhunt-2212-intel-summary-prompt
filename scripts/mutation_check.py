"""变异自证：证明测试真的能抓住三类回归。

A 相：原样跑 pytest，应全过。
B 相：把源码复制到家目录临时目录，逐个注入变异后跑 pytest，
      每个变异都应让对应测试变红（否则测试是摆设）：
  M1：validate.py 的 URL 正则改成永不匹配 → 含 URL 的输出不再被判不合格，
      test_ac2 应变红。
  M2：client.py 的 MAX_ATTEMPTS 改成 1（取消自动重试）→ 首调不合格后
      不再重试，test_ac2 的重试成功用例应变红。
  M3：schema.py 的 MAX_SUMMARY_CHARS 改成 100000（放宽 150 字上限）→
      超长摘要不再被判不合格，test_ac1 应变红。
C 相：核对原文件 SHA256 未变，再跑一遍 pytest，应全过。

临时目录用家目录（/tmp 只有约 512M tmpfs，不堆大目录）。
通过打印 MUTATION CHECK: PASS，任一环节不符即退出非零。
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TMP_BASE = Path.home() / ".cache" / "clawhunt-tmp"
TMP_BASE.mkdir(parents=True, exist_ok=True)

MUTATIONS = [
    (
        "M1",
        "src/intel_summary/validate.py",
        "URL_PATTERN = re.compile(r\"https?://|www\\.|[A-Za-z0-9-]+\\.(com|cn|net|org|io)\\b\")",
        "URL_PATTERN = re.compile(r\"(?!)\")",
        "test_ac2_url_retry.py",
    ),
    (
        "M2",
        "src/intel_summary/client.py",
        "MAX_ATTEMPTS = 2  # 首次 + 自动重试 1 次",
        "MAX_ATTEMPTS = 1  # 首次 + 自动重试 1 次",
        "test_ac2_url_retry.py",
    ),
    (
        "M3",
        "src/intel_summary/schema.py",
        "MAX_SUMMARY_CHARS = 150",
        "MAX_SUMMARY_CHARS = 100000",
        "test_ac1_length_schema.py",
    ),
]

SKIP_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache"}
SKIP_FILES = {"MANIFEST.sha256"}


def run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=300)


def sha256_tree(root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = str(path.relative_to(root))
        if rel in SKIP_FILES or any(p in SKIP_DIRS for p in path.relative_to(root).parts):
            continue
        out[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


def pytest_pass(cwd: Path, test_file: str | None = None) -> tuple[bool, str]:
    cmd = [sys.executable, "-m", "pytest", "-q"]
    if test_file:
        cmd.append(f"tests/{test_file}")
    proc = run(cmd, cwd)
    tail = (proc.stdout + proc.stderr).strip().splitlines()[-1] if (proc.stdout + proc.stderr).strip() else ""
    return proc.returncode == 0, tail


def main() -> int:
    before = sha256_tree(ROOT)
    print("=== A 相：原样 pytest ===")
    ok, tail = pytest_pass(ROOT)
    print(f"A 相：{'PASS' if ok else 'FAIL'} ({tail})")
    if not ok:
        print("MUTATION CHECK: FAIL（A 相未通过）")
        return 1

    tmp = Path(tempfile.mkdtemp(prefix="2212-mutation-", dir=TMP_BASE))
    try:
        for name, rel, old, new, test_file in MUTATIONS:
            work = tmp / name
            shutil.copytree(
                ROOT, work,
                ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", "evidence"),
            )
            target = work / rel
            text = target.read_text(encoding="utf-8")
            assert old in text, f"{name}: 锚点未找到于 {rel}"
            target.write_text(text.replace(old, new, 1), encoding="utf-8")
            ok, tail = pytest_pass(work, test_file)
            print(f"{name}（{rel} 变异）：pytest 应失败，实际 {'FAIL' if not ok else 'PASS'} ({tail})")
            if ok:
                print(f"MUTATION CHECK: FAIL（{name} 变异未被测试抓住）")
                return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("=== C 相：原文件未变 + 重跑 pytest ===")
    after = sha256_tree(ROOT)
    if before != after:
        changed = sorted(set(before) ^ set(after))
        print(f"MUTATION CHECK: FAIL（原文件被改动：{changed}）")
        return 1
    print("C 相：原文件 SHA256 未变")
    ok, tail = pytest_pass(ROOT)
    print(f"C 相：{'PASS' if ok else 'FAIL'} ({tail})")
    if not ok:
        print("MUTATION CHECK: FAIL（C 相未通过）")
        return 1
    print("MUTATION CHECK: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
