"""Saved SQL execution must remain tied to real PostgreSQL and current inputs."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
from types import SimpleNamespace
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from postgres_review import NOTEBOOK, RECEIPT, RESULTS, saved_review, write_verification


class PostgresReviewTests(unittest.TestCase):
    def test_received_execution_is_current_and_complete(self):
        receipt=saved_review(ROOT)
        self.assertEqual(receipt["database_engine"],"postgresql")
        self.assertTrue(receipt["checks_passed"])
        self.assertEqual(receipt["table_counts"]["resorts"],293)
        self.assertEqual(receipt["table_counts"]["station_winters"],400)
        self.assertEqual(receipt["n_queries"],9)

    def test_sqlite_cannot_be_reported_as_live_postgresql(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError,"requires PostgreSQL"):
                write_verification(Path(folder),SimpleNamespace(dialect=SimpleNamespace(name="sqlite")),None,{})
            self.assertEqual(list(Path(folder).iterdir()),[])

    def test_changed_result_or_source_invalidates_the_receipt(self):
        receipt=json.loads((ROOT/RECEIPT).read_text())
        names=[RECEIPT,RESULTS,NOTEBOOK,"db/sci_alpi.db",*("data/processed/"+n for n in receipt["source_sha256"])]
        for changed in [RESULTS,"data/processed/resorts_features.csv"]:
            with self.subTest(changed=changed),tempfile.TemporaryDirectory() as folder:
                root=Path(folder)
                for name in names:
                    target=root/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,target)
                self.assertEqual(saved_review(root),receipt)
                with (root/changed).open("a") as stream:stream.write("\n")
                with self.assertRaisesRegex(ValueError,"stale|changed"):
                    saved_review(root)
