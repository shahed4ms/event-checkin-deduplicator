import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run_audit(path):
    return subprocess.run(
        [sys.executable, str(ROOT / "audit.py"), str(path)],
        capture_output=True,
        text=True,
    )


class AuditTests(unittest.TestCase):
    def test_out_of_order_and_cross_event_scans(self):
        result = run_audit(ROOT / "demo.csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "event,attendee,first_scan,repeat_scans",
            "talk,A01,2026-12-01T11:00:00Z,0",
            "workshop,A01,2026-12-01T09:00:00Z,1",
            "workshop,A02,2026-12-01T09:03:00Z,0",
        ])

    def test_invalid_late_row_produces_no_partial_report(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.csv"
            path.write_text(
                (ROOT / "demo.csv").read_text() + "talk,A03,2026-12-01T11:00:00+05:30\n",
                encoding="utf-8",
            )
            result = run_audit(path)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("row 6", result.stderr)
