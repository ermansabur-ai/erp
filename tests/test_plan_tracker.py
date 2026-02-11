import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import plan_tracker as pt


class PlanTrackerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "tasks.json"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_and_complete_item(self):
        with patch.object(pt, "DATA_FILE", self.data_file):
            item = pt.add_item("Elektrik öde", "odeme", "2026-02-18", "online")
            self.assertEqual(item.id, 1)
            saved = json.loads(self.data_file.read_text(encoding="utf-8"))
            self.assertEqual(saved[0]["status"], "open")

            done = pt.complete_item(1)
            self.assertEqual(done.status, "done")

    def test_upcoming_filters_done(self):
        with patch.object(pt, "DATA_FILE", self.data_file):
            pt.add_item("Açık", "is", "2099-01-02", "")
            pt.add_item("Bitecek", "is", "2099-01-03", "")
            pt.complete_item(2)

            with patch("plan_tracker.date") as fake_date:
                from datetime import date as real_date

                fake_date.today.return_value = real_date(2099, 1, 1)
                fake_date.side_effect = lambda *args, **kwargs: real_date(*args, **kwargs)
                result = pt.upcoming_items(days=5)

            self.assertEqual(len(result), 1)
            self.assertEqual(result[0].title, "Açık")


if __name__ == "__main__":
    unittest.main()
