import tempfile
import unittest
from pathlib import Path

from envirotrace.ingest import read_station
from envirotrace.model import parse_timestamp


class IngestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name) / "telemetry.csv"

    def write(self, rows):
        self.source.write_text(
            "station,timestamp,temperature_c,quality\n" + rows, encoding="utf-8"
        )

    def test_station_filter_and_timestamp_order(self):
        self.write("a,2026-11-03T09:00:00Z,25,good\n"
                   "b,2026-11-03T08:00:00Z,19,good\n"
                   "a,2026-11-03T08:00:00Z,20,good\n")
        result = read_station(self.source, "a")
        self.assertEqual([r.temperature_c for r in result], [20, 25])

    def test_duplicate_instants_across_offsets_rejected(self):
        self.write("a,2026-11-03T08:00:00Z,20,good\n"
                   "a,2026-11-03T09:00:00+01:00,23,good\n")
        with self.assertRaisesRegex(ValueError, "duplicate timestamp"):
            read_station(self.source, "a")

    def test_missing_observation_is_kept(self):
        self.write("a,2026-11-03T08:00:00Z,,missing\n")
        self.assertFalse(read_station(self.source, "a")[0].usable)

    def test_nonfinite_temperature_rejected(self):
        self.write("a,2026-11-03T08:00:00Z,nan,good\n")
        with self.assertRaisesRegex(ValueError, "finite"):
            read_station(self.source, "a")

    def test_offset_required(self):
        with self.assertRaisesRegex(ValueError, "offset"):
            parse_timestamp("2026-11-03T08:00:00")
