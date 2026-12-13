"""Resolve prior seasons from the pinned first-parent chain and archived files."""

import argparse
import gzip
import json
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from tools import history, sources


def configure(y, root):
    dates = [
        date(y, 11, {2023: 4, 2024: 2, 2025: 1}[y]) + timedelta(weeks=i)
        for i in range(24)
    ]
    assert all(t.weekday() == 5 for t in dates)
    sources.ROOT = root
    history.DATES = sources.DATES = dates
    sources.LAST_TARGET = dates[-1] + timedelta(weeks=3)
    sources.MODELS = sources.MODELS[:2]
    return dates


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("repo", type=Path)
    p.add_argument("--cache", type=Path, default=HERE.parent / ".cache")
    args = p.parse_args()
    for year in (2023, 2024):
        folder = HERE / str(year)
        configure(year, folder)
        data = folder / "data"
        assert history.from_git(args.repo) == gzip.decompress(
            (data / "first-parent.csv.gz").read_bytes()
        )
        with tempfile.TemporaryDirectory() as temp:
            sources.build(args.cache, Path(temp), False)
            for name in ["vintages.csv.gz", "forecasts.csv.gz"]:
                assert gzip.decompress((data / name).read_bytes()) == gzip.decompress(
                    (Path(temp) / name).read_bytes()
                )
            assert json.loads((data / "jurisdictions.json").read_text()) == json.loads(
                (Path(temp) / "jurisdictions.json").read_text()
            )
