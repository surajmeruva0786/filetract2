"""Evaluate the frozen Day 6 pipeline on the held-out test split."""

import argparse
from pathlib import Path

from filetract.pipeline import DEFAULT_CONFIG
from scripts.day6_validate import run


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path("artifacts/day2"))
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--output", type=Path, default=Path("artifacts/day8/test.json"))
    args = parser.parse_args()
    run(args.dataset, args.config, args.output, split="test")
