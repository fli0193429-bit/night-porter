import json
import tempfile
import unittest
from pathlib import Path

from night_porter.audit import AuditTrail


class AuditTests(unittest.TestCase):
    def test_entries_form_a_hash_chain(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audit.jsonl"
            audit = AuditTrail(path)
            first = audit.record("np-test", "first", allowed=True)
            second = audit.record("np-test", "second", allowed=False)
            self.assertEqual(second["previous_hash"], first["hash"])
            self.assertEqual(len(second["hash"]), 64)

    def test_separate_writers_refresh_the_shared_tail(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audit.jsonl"
            browser_writer = AuditTrail(path)
            playwright_writer = AuditTrail(path)
            first = browser_writer.record("np-browser", "first")
            second = playwright_writer.record("np-playwright", "second")
            third = browser_writer.record("np-browser", "third")
            self.assertEqual(second["previous_hash"], first["hash"])
            self.assertEqual(third["previous_hash"], second["hash"])

