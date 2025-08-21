from __future__ import annotations

from pathlib import Path
from typing import Any

from Bio import Entrez


def query_pubmed(
    query: str,
    retmax: int,
    email: str,
    date_start: str | None = None,
    date_end: str | None = None,
) -> tuple[int, bytes | str]:
    """Query PubMed and return (count, EndNote XML content).

    The content may be `bytes` or `str` depending on underlying I/O; callers should
    handle both. Our writer will encode text to UTF-8 if necessary.

    Parameters
    - query: PubMed query string
    - retmax: maximum number of records to retrieve
    - email: contact email registered with NCBI
    - date_start/date_end: optional date window (YYYY or YYYY/MM/DD)
    """
    if not email:
        print("\tWARNING: ENTREZ_EMAIL is not set; set it via config or ENV.")
    Entrez.email = email or None  # type: ignore[assignment]

    esearch_kwargs: dict[str, Any] = {"db": "pubmed", "term": query, "retmax": retmax}
    if date_start or date_end:
        # PubMed expects YYYY or YYYY/MM/DD
        esearch_kwargs["mindate"] = date_start or "1800"
        esearch_kwargs["maxdate"] = date_end or "3000"
        esearch_kwargs["datetype"] = "pdat"

    with Entrez.esearch(**esearch_kwargs) as search_handle:  # type: ignore[misc]
        search_results = Entrez.read(search_handle)

    try:
        id_list = search_results.get("IdList")  # type: ignore[assignment]
    except Exception:
        print(f"\tERROR: Unexpected search result format: {type(search_results)}")
        return (0, b"")

    if not id_list:
        print("\tWARNING: search yielded no results :(")
        return (0, b"")


    with Entrez.efetch(
        db="pubmed", id=",".join(id_list), retmode="xml", rettype="endnote"
    ) as fetch_handle:
        endnote_xml = fetch_handle.read()

    return (len(id_list), endnote_xml)


def write_pubmed_results(xml_content: bytes | str, filepath: str | Path) -> None:
    """Write EndNote XML content to file, encoding text as UTF-8 if needed."""
    try:
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        data: bytes
        if isinstance(xml_content, str):
            data = xml_content.encode("utf-8")
        else:
            data = xml_content
        with open(filepath, "wb") as file:
            file.write(data)
        print(f"\tEndNote XML data written to `{filepath}`")
    except Exception as exc:
        print(f"\tERROR: Could not write PubMed results: {exc}")
