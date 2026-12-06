#!/usr/bin/env python3
"""Tests for tap_drill_chart."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tap_drill_chart import lookup, main, normalize_thread, percent_engagement


class TestLookup(unittest.TestCase):
    def test_m8(self):
        key, drill, major, pitch = lookup("M8x1.25")
        self.assertEqual(key, "M8x1.25")
        self.assertAlmostEqual(major, 8.0)
        self.assertAlmostEqual(pitch, 1.25)
        self.assertAlmostEqual(drill, 6.8)

    def test_coarse_default(self):
        key, _, _, _ = lookup("M10")
        self.assertEqual(key, "M10x1.5")

    def test_unc(self):
        key, drill, major, pitch = lookup("1/4-20")
        self.assertEqual(key, "1/4-20")
        self.assertGreater(major, drill)

    def test_unknown(self):
        with self.assertRaises(ValueError):
            lookup("M99x9")


class TestEngagement(unittest.TestCase):
    def test_basic(self):
        # (8-6.8)/1.25*100 = 96
        self.assertAlmostEqual(percent_engagement(8.0, 1.25, 6.8), 96.0)

    def test_bad_pitch(self):
        with self.assertRaises(ValueError):
            percent_engagement(8.0, 0.0, 6.8)


class TestCLI(unittest.TestCase):
    def test_thread(self):
        self.assertEqual(main(["--thread", "M8x1.25"]), 0)

    def test_drill(self):
        self.assertEqual(main(["--thread", "M8x1.25", "--drill", "6.9"]), 0)

    def test_list(self):
        self.assertEqual(main(["--list"]), 0)


if __name__ == "__main__":
    unittest.main()
