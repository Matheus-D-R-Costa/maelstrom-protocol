import gzip
import json
import tempfile
import unittest
from pathlib import Path

from tools.p0_pumpswap.pool_metadata import read_pool_ids


class PoolMetadataTests(unittest.TestCase):
    def test_reads_unique_pool_ids_from_gzip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl.gz"
            with gzip.open(path, "wt") as fh:
                fh.write(json.dumps({"pool": "A"}) + "\n")
                fh.write(json.dumps({"pool": "A"}) + "\n")
                fh.write(json.dumps({"pool": "B"}) + "\n")
                fh.write(json.dumps({"event_type": "aux"}) + "\n")
            self.assertEqual(read_pool_ids([path]), ["A", "B"])


if __name__ == "__main__":
    unittest.main()
