"""Minimal configuration helpers for the simplified PubMed query tool."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
import tomllib

# Default locations (relative to repository root)
INPUTS_DIR = Path("inputs")
OUTPUTS_DIR = Path("outputs")

# Default config file path
DEFAULT_CONFIG_PATH = INPUTS_DIR / "config.toml"


@dataclass
class Config:
    """Runtime configuration loaded from TOML and/or CLI overrides."""

    email: str = os.getenv("ENTREZ_EMAIL", "")
    retmax: int = int(os.getenv("RETMAX", "100"))
    date_start: str | None = None  # YYYY/MM/DD or YYYY
    date_end: str | None = None
    queries: list[str] | None = None
    queries_dir: str | None = None


def load_config(path: Path | str | None) -> Config:
    """Load configuration from TOML file if present; otherwise defaults.

    Uses the standard library `tomllib` (no extra dependency required).
    """
    cfg = Config()
    if path is None:
        path = DEFAULT_CONFIG_PATH
    p = Path(path)
    if not p.exists():
        return cfg

    try:
        with p.open("rb") as f:
            data = tomllib.load(f)
    except Exception:
        return cfg

    # Only map known keys; ignore extras to stay simple
    cfg.email = str(data.get("email", cfg.email) or cfg.email)
    if "retmax" in data:
        try:
            cfg.retmax = int(data["retmax"])  # type: ignore[assignment]
        except Exception:
            pass
    cfg.date_start = data.get("date_start", cfg.date_start)
    cfg.date_end = data.get("date_end", cfg.date_end)
    if isinstance(data.get("queries"), list):
        cfg.queries = [str(q) for q in data["queries"]]
    if "queries_dir" in data and data["queries_dir"]:
        cfg.queries_dir = str(data["queries_dir"])
    return cfg


def ensure_output_dir(base: Path | str = OUTPUTS_DIR) -> Path:
    p = Path(base)
    p.mkdir(parents=True, exist_ok=True)
    return p
