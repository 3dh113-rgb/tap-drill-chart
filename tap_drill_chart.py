#!/usr/bin/env python3
"""Common shop tap-drill sizes and approximate % thread engagement."""

from __future__ import annotations

import argparse
import sys
from typing import Dict, Optional, Tuple

# Common shop tap-drill recommendations (metric coarse / fine and a modest UNC set).
# These are widely circulated shop values — NOT a replacement for a handbook or standard.
# Format: thread_key -> (tap_drill_mm, major_dia_mm, pitch_mm)
# For inch threads, diameters stored in mm for engagement math; display notes inch.

METRIC: Dict[str, Tuple[float, float, float]] = {
    # key: (common_tap_drill_mm, major_d_mm, pitch_mm)
    "M3x0.5": (2.5, 3.0, 0.5),
    "M4x0.7": (3.3, 4.0, 0.7),
    "M5x0.8": (4.2, 5.0, 0.8),
    "M6x1": (5.0, 6.0, 1.0),
    "M6x1.0": (5.0, 6.0, 1.0),
    "M8x1.25": (6.8, 8.0, 1.25),
    "M10x1.5": (8.5, 10.0, 1.5),
    "M12x1.75": (10.2, 12.0, 1.75),
    "M14x2": (12.0, 14.0, 2.0),
    "M16x2": (14.0, 16.0, 2.0),
    "M20x2.5": (17.5, 20.0, 2.5),
}

UNC: Dict[str, Tuple[float, float, float]] = {
    # drill in mm, major in mm, pitch in mm (1/tpi)
    # #10-24, 1/4-20, 5/16-18, 3/8-16, 1/2-13 — common shop drills
    "#10-24": (4.0894, 4.826, 25.4 / 24),  # #21 drill ≈ 0.159"
    "1/4-20": (5.1054, 6.35, 25.4 / 20),   # #7 ≈ 0.201"
    "5/16-18": (6.5278, 7.9375, 25.4 / 18),  # F ≈ 0.257"
    "3/8-16": (7.9375, 9.525, 25.4 / 16),  # 5/16"
    "1/2-13": (10.7188, 12.7, 25.4 / 13),  # 27/64"
}


def normalize_thread(name: str) -> str:
    s = name.strip().upper().replace(" ", "")
    # M6 -> M6x1 (coarse default)
    if s.startswith("M") and "X" not in s:
        defaults = {
            "M3": "M3x0.5",
            "M4": "M4x0.7",
            "M5": "M5x0.8",
            "M6": "M6x1",
            "M8": "M8x1.25",
            "M10": "M10x1.5",
            "M12": "M12x1.75",
            "M14": "M14x2",
            "M16": "M16x2",
            "M20": "M20x2.5",
        }
        if s in defaults:
            return defaults[s]
    # normalize M8X1.25 -> M8x1.25
    if s.startswith("M") and "X" in s:
        body, pitch = s.split("X", 1)
        return f"{body}x{pitch}"
    return s


def lookup(thread: str) -> Tuple[str, float, float, float]:
    key = normalize_thread(thread)
    if key in METRIC:
        drill, major, pitch = METRIC[key]
        return key, drill, major, pitch
    # UNC keys keep original casing style
    for k, v in UNC.items():
        if key == k.upper() or thread.strip().upper() == k.upper():
            drill, major, pitch = v
            return k, drill, major, pitch
    known = sorted(set(METRIC) | set(UNC))
    raise ValueError(f"unknown thread {thread!r}; known: {', '.join(known)}")


def percent_engagement(major_d: float, pitch: float, drill_d: float) -> float:
    """
    Approximate % thread engagement (common shop formula):

        % = (major - drill) / pitch * 100

    For 60° threads this is a widely used approximation, not a full thread form study.
    """
    if pitch <= 0:
        raise ValueError("pitch must be positive")
    if drill_d <= 0 or major_d <= 0:
        raise ValueError("diameters must be positive")
    return (major_d - drill_d) / pitch * 100.0


def _fmt(x: float) -> str:
    return f"{x:.4g}"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="tap-drill-chart",
        description=(
            "Common shop tap-drill sizes and approximate %% thread engagement. "
            "Values are typical shop chart numbers, not a handbook replacement."
        ),
    )
    p.add_argument(
        "--thread",
        help="Thread, e.g. M8x1.25, M10, 1/4-20",
    )
    p.add_argument(
        "--drill",
        type=float,
        help="Chosen drill diameter in mm (compute engagement for --thread)",
    )
    p.add_argument(
        "--list",
        action="store_true",
        help="List built-in common shop entries",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.list:
            print("=== Common shop tap-drill values (not a standard) ===")
            print("METRIC:")
            for k in sorted(set(METRIC)):
                d, maj, pitch = METRIC[k]
                eng = percent_engagement(maj, pitch, d)
                print(
                    f"  {k:12s} tap_drill≈{_fmt(d)} mm  "
                    f"major={_fmt(maj)} pitch={_fmt(pitch)}  ~{_fmt(eng)}% eng."
                )
            print("UNC (drill shown in mm):")
            for k in UNC:
                d, maj, pitch = UNC[k]
                eng = percent_engagement(maj, pitch, d)
                print(
                    f"  {k:12s} tap_drill≈{_fmt(d)} mm  "
                    f"major={_fmt(maj)} pitch={_fmt(pitch)}  ~{_fmt(eng)}% eng."
                )
            return 0

        if not args.thread:
            parser.error("provide --thread (or --list)")

        key, chart_drill, major, pitch = lookup(args.thread)
        print(f"thread:     {key}")
        print(f"major_d:    {_fmt(major)} mm")
        print(f"pitch:      {_fmt(pitch)} mm")
        print(f"chart_drill≈{_fmt(chart_drill)} mm  (common shop value)")
        chart_eng = percent_engagement(major, pitch, chart_drill)
        print(f"chart_%eng≈ {_fmt(chart_eng)} %  (approx. shop formula)")

        if args.drill is not None:
            eng = percent_engagement(major, pitch, args.drill)
            print(f"chosen_drill {_fmt(args.drill)} mm -> ~{_fmt(eng)} % engagement")
            print(
                "note: % engagement uses (major-drill)/pitch*100; "
                "common shop approximation only"
            )
        else:
            print(
                "tip: pass --drill <mm> to estimate engagement for a chosen drill"
            )
        print(
            "disclaimer: chart sizes are common shop values, "
            "not a replacement for a handbook or standard"
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
