"""Use only main's first-parent chain to reconstruct the forecast tree at each Saturday deadline."""

import argparse
import csv
import gzip
import io
import subprocess
from datetime import UTC, datetime
from itertools import pairwise
from pathlib import Path

from forecast_vintages.design import DATES, REV, ROOT


def resolve(path):
    with gzip.open(path, "rt") as f:
        chain = list(csv.DictReader(f))
    if not chain or chain[0]["sha"] != REV:
        raise ValueError("incorrect pinned head")
    for a, b in pairwise(chain):
        if a["parent"] != b["sha"]:
            raise ValueError("broken first-parent ancestry")
    weekly = {}
    for day in DATES:
        cut = int(datetime.fromisoformat(str(day) + "T23:59:59+00:00").timestamp())
        row = next(x for x in chain if int(x["timestamp"]) <= cut)
        weekly[str(day)] = {
            "sha": row["sha"],
            "commit_time": datetime.fromtimestamp(
                int(row["timestamp"]), tz=UTC
            ).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
    return weekly


def from_git(repo):
    text = subprocess.check_output(
        ["git", "-C", str(repo), "log", "--first-parent", "--format=%H,%ct,%P", REV],
        text=True,
    )
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\n")
    w.writerow(["sha", "timestamp", "parent"])
    lower = int(datetime.fromisoformat(str(DATES[0]) + "T23:59:59+00:00").timestamp())
    for line in text.splitlines():
        sha, t, parents = line.split(",")
        if not parents:
            raise ValueError("provide history through October 2025")
        w.writerow([sha, t, parents.split()[0]])
        if int(t) < lower:
            break
    else:
        raise ValueError("incomplete upstream ancestry")
    return s.getvalue().encode()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--out", type=Path, default=ROOT / "data/first-parent.csv.gz")
    p.add_argument("--record", action="store_true")
    a = p.parse_args()
    blob = from_git(a.repo)
    if a.record:
        if a.out.exists():
            p.error("history output already exists")
        with (
            a.out.open("wb") as f,
            gzip.GzipFile(filename="", fileobj=f, mode="wb", mtime=0) as gz,
        ):
            gz.write(blob)
    elif gzip.decompress(a.out.read_bytes()) != blob:
        raise ValueError("public git ancestry differs")
    resolve(a.out)
    print(
        f"{len(blob.splitlines()) - 1:,} mainline commit headers checked for {len(DATES)} issue cutoffs."
    )
