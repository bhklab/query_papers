from pathlib import Path
import unittest
from unittest.mock import patch

from src.query_papers.query_pubmed import query_pubmed, write_pubmed_results


class DummyHandle:
    def __init__(self, payload):
        self._payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def read(self):
        return self._payload


class TestQueryPubMedMock(unittest.TestCase):
    @patch("Bio.Entrez.efetch")
    @patch("Bio.Entrez.esearch")
    @patch("Bio.Entrez.read")
    def test_query_and_write(self, mock_read, mock_esearch, mock_efetch):
        # Mock search to return two IDs (simple dict is enough)
        mock_read.return_value = {"IdList": ["1", "2"]}
        mock_esearch.return_value = DummyHandle(None)
        # Mock fetch to return XML text
        mock_efetch.return_value = DummyHandle("<xml>ok</xml>")

        count, xml = query_pubmed(
            "EGFR", retmax=10, email="x@y.com", date_start="2010", date_end="2011"
        )
        self.assertEqual(count, 2)
        self.assertTrue(isinstance(xml, (bytes, str)))

        out = Path("/tmp/test_result.xml")
        try:
            write_pubmed_results(xml, out)
            self.assertTrue(out.exists())
            content = out.read_text(encoding="utf-8")
            self.assertIn("<xml>ok</xml>", content)
        finally:
            try:
                out.unlink()
            except FileNotFoundError:
                pass


if __name__ == "__main__":
    unittest.main()
