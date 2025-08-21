from __future__ import annotations

import sys
from pathlib import Path

# Allow running without installing the package by adding ./src to sys.path
repo_root = Path(__file__).resolve().parent
src_path = repo_root / "src"
if src_path.exists():
    sys.path.insert(0, str(src_path))

from query_papers.cli import main  # noqa: E402  (import after sys.path adjustment)


if __name__ == "__main__":
    raise SystemExit(main())
