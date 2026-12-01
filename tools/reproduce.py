"""Recompute and compare all score and release ledgers in an empty destination."""

import gzip
import tempfile
from pathlib import Path

from forecast_vintages.design import ROOT
from tools.analyze import main
from tools.depth import report
from tools.verify import check

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        main(out)
        report(out)
        check(out)
        for name in (
            "availability.csv.gz",
            "scorecards.csv.gz",
            "state-horizon.csv",
            "summary.json",
            "detail.json",
        ):
            a = (ROOT / "results" / name).read_bytes()
            b = (out / name).read_bytes()
            if name.endswith(".gz"):
                a, b = gzip.decompress(a), gzip.decompress(b)
            if a != b:
                raise ValueError(f"replication differs in {name}")
    print(
        "All released scores, denominators, group comparisons and revision decisions regenerated."
    )
