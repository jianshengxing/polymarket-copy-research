#!/usr/bin/env python3
"""Sanity tests for Top 5 report generation."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.top5_report import generate_top5_report


class Top5ReportGenerationTest(unittest.TestCase):
    """Verify report generation produces expected output file."""

    def test_generate_top5_report_writes_markdown(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_path = Path(tmp_dir) / "TOP5_DEEP_BACKTEST_REPORT.md"
            generate_top5_report(output_path=out_path, root=repo_root)

            self.assertTrue(out_path.exists())
            content = out_path.read_text(encoding="utf-8")
            self.assertIn("# Top 5 Polymarket Candidate Deep Backtest Report", content)
            self.assertIn("## Top 5 Candidates", content)
            self.assertGreaterEqual(content.count("### Rank"), 5)


if __name__ == "__main__":
    unittest.main()
