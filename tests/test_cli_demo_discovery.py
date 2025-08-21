import unittest

from src.query_papers.cli import gather_queries_from_dir


class TestCLIDemoDiscovery(unittest.TestCase):
    def test_demo_queries_exist(self):
        qs = gather_queries_from_dir("inputs/example/queries")
        self.assertTrue(len(qs) >= 1)

    def test_nonexistent_dir(self):
        qs = gather_queries_from_dir("inputs/does_not_exist")
        self.assertEqual(qs, [])


if __name__ == "__main__":
    unittest.main()

