import os
from pathlib import Path
import unittest

from src.query_papers.constants import load_config, Config
from src.query_papers.cli import sanitize_name


class TestConfigAndUtils(unittest.TestCase):
    def test_sanitize_name(self):
        self.assertEqual(sanitize_name(" Lung Cancer "), "Lung_Cancer")
        self.assertEqual(sanitize_name("@@weird!!name##"), "weird_name")
        self.assertEqual(sanitize_name(""), "query")

    def test_load_config_defaults_when_missing(self):
        cfg = load_config(Path("nonexistent.toml"))
        self.assertIsInstance(cfg, Config)
        self.assertEqual(cfg.retmax, int(os.getenv("RETMAX", "100")))

    def test_load_config_from_file(self):
        toml_text = (
            'email = "abc@xyz.com"\n'
            "retmax = 25\n"
            'date_start = "2010"\n'
            'date_end = "2020/12/31"\n'
            'queries = ["A", "B"]\n'
        )
        p = Path("/tmp/test_config.toml")
        p.write_text(toml_text, encoding="utf-8")
        try:
            cfg = load_config(p)
            self.assertEqual(cfg.email, "abc@xyz.com")
            self.assertEqual(cfg.retmax, 25)
            self.assertEqual(cfg.date_start, "2010")
            self.assertEqual(cfg.date_end, "2020/12/31")
            self.assertEqual(cfg.queries, ["A", "B"])
        finally:
            try:
                p.unlink()
            except FileNotFoundError:
                pass


if __name__ == "__main__":
    unittest.main()
