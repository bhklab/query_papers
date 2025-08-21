from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path
from typing import Iterable

from .constants import (
    OUTPUTS_DIR,
    DEFAULT_CONFIG_PATH,
    ensure_output_dir,
    load_config,
)
from .query_pubmed import query_pubmed, write_pubmed_results


def sanitize_name(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_") or "query"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run simple PubMed queries (config-only) and save EndNote XML + summary."
    )
    parser.add_argument(
        "--config",
        default=str(DEFAULT_CONFIG_PATH),
        help="Path to TOML config (default: inputs/config.toml)",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run using example inputs under inputs/example/",
    )
    return parser.parse_args()


def read_text_file(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8").strip()
    except Exception:
        return ""


def gather_queries_from_dir(dirpath: str | None) -> list[tuple[str, str]]:
    """Return a list of (label, query) pairs.

    - inline queries are labeled as query_1, query_2, ...
    - query files are labeled by their basename
    - directory queries include all .txt files (non-recursive)
    """
    collected: list[tuple[str, str]] = []
    if not dirpath:
        return collected
    dp = Path(dirpath)
    if dp.exists() and dp.is_dir():
        for p in sorted(dp.glob("*.txt")):
            content = read_text_file(p)
            if content:
                collected.append((p.stem, content))
    return collected


def write_summary(rows: Iterable[tuple[str, int, str]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        f.write("name,count,query\n")
        for name, count, query in rows:
            safe_query = query.replace("\n", " ").replace("\r", " ")
            f.write(f'"{name}",{count},"{safe_query}"\n')


def main() -> int:
    args = parse_args()

    cfg = load_config(args.config)

    # Demo mode: use example queries folder directly
    if args.demo:
        demo_dir = "inputs/example/queries"
        queries = gather_queries_from_dir(demo_dir)
        if not queries:
            print("Demo mode: no example queries found under inputs/example/queries.")
            return 1
    else:
        # Config-only: use queries list or queries_dir
        queries: list[tuple[str, str]] = []
        if cfg.queries:
            queries = [
                (f"query_{i}", q)
                for i, q in enumerate(cfg.queries, start=1)
                if isinstance(q, str) and q.strip()
            ]
        if not queries and cfg.queries_dir:
            queries = gather_queries_from_dir(cfg.queries_dir)

    if not queries:
        print(
            "No config-specified queries found. Create inputs/config.toml or run with --demo."
        )
        return 1

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_base = ensure_output_dir(OUTPUTS_DIR)
    run_dir = Path(out_base) / timestamp
    run_dir.mkdir(parents=True, exist_ok=True)
    summary_path = run_dir / "summary.csv"

    print(f"Running {len(queries)} queries. Output: {run_dir}")

    summary_rows: list[tuple[str, int, str]] = []
    for idx, (name, q) in enumerate(queries, start=1):
        print(f"\n({idx}/{len(queries)}) Query `{name}` ...")
        count, xml = query_pubmed(
            q,
            retmax=cfg.retmax,
            email=cfg.email,
            date_start=cfg.date_start,
            date_end=cfg.date_end,
        )
        if xml:
            out_file = run_dir / f"results_{sanitize_name(name)}.xml"
            write_pubmed_results(xml, out_file)
        summary_rows.append((name, int(count), q))

    write_summary(summary_rows, summary_path)

    total = sum(c for _, c, _ in summary_rows)
    print(f"\nDone. Total records found: {total}")
    print(f"Summary CSV: {summary_path}")
    return 0
