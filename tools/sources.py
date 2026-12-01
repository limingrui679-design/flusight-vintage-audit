"""Resolve historical commit deadlines, pin publisher bytes and extract matched forecast and observation inputs."""

import argparse
import concurrent.futures
import csv
import gzip
import hashlib
import json
import shutil
import subprocess
import time
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlencode

from forecast_vintages.design import (
    DATES,
    LAST_TARGET,
    LEVELS,
    MODELS,
    REV,
    ROOT,
    STATES,
    TARGET,
    TRUTH_BLOB,
    UPSTREAM,
)


def download(url, path, *, optional=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".partial")
    for i in range(6):
        run = subprocess.run(
            [
                "curl",
                "-LsS",
                "--compressed",
                "--connect-timeout",
                "12",
                "--max-time",
                "150",
                "-w",
                "%{http_code}",
                "-o",
                str(tmp),
                url,
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        if run.returncode == 0 and run.stdout == "200":
            tmp.replace(path)
            return True
        if run.returncode == 0 and run.stdout == "404" and optional:
            tmp.unlink(missing_ok=True)
            return False
        time.sleep(min(6, 1 + i))
    raise OSError(f"retrieval failed for {url} ({run.returncode}; HTTP {run.stdout})")


def weekly_commit(day, cache):
    key = day.isoformat()
    saved = cache / f"commit-{key}.json"
    if not saved.exists():
        query = urlencode({"sha": "main", "until": key + "T23:59:59Z", "per_page": 1})
        route = f"repos/{UPSTREAM}/commits?{query}"
        if shutil.which("gh"):
            for i in range(4):
                result = subprocess.run(
                    ["gh", "api", route], check=False, capture_output=True
                )
                if result.returncode == 0:
                    saved.write_bytes(result.stdout)
                    break
                time.sleep(1 + i)
        if not saved.exists():
            download("https://api.github.com/" + route, saved)
    record = json.loads(saved.read_text())[0]
    stamp = record["commit"]["committer"]["date"]
    if stamp > key + "T23:59:59Z":
        raise ValueError("commit arrived after forecast cutoff")
    return key, {"sha": record["sha"], "commit_time": stamp}


def acquire(rev, suffix, cache, name, old=None, optional=False):
    url = f"https://raw.githubusercontent.com/{UPSTREAM}/{rev}/{suffix}"
    path = cache / name
    if old and old["url"] != url:
        raise ValueError("source path drift")
    if not path.exists() and not download(url, path, optional=optional):
        record = {"url": url, "absent": True}
        if old is not None and record != old:
            raise ValueError(f"missing immutable source {name}")
        return record
    data = path.read_bytes()
    rec = {"url": url, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    if name == "time-series.csv":
        sha = hashlib.sha1(
            f"blob {len(data)}\0".encode() + data, usedforsecurity=False
        ).hexdigest()
        if sha != TRUTH_BLOB:
            raise ValueError("upstream git blob mismatch")
    if old is not None and rec != old:
        raise ValueError(f"source revision mismatch {name}")
    return rec


def write_gzip(out, header, rows):
    import io

    with (
        out.open("wb") as raw,
        gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as gz,
        io.TextIOWrapper(gz, encoding="utf8", newline="") as f,
    ):
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def build(cache, out, record):
    out.mkdir(parents=True, exist_ok=True)
    cache.mkdir(parents=True, exist_ok=True)
    mfile = ROOT / "data/sources.json"
    if record and mfile.exists():
        raise ValueError("source manifest already exists")
    existing = {} if record else json.loads(mfile.read_text())
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        snapshots = (
            dict(pool.map(lambda d: weekly_commit(d, cache), DATES))
            if record
            else existing["weekly_snapshots"]
        )
        jobs = [(REV, "target-data/time-series.csv", "time-series.csv", False)]
        for day in DATES:
            key = day.isoformat()
            for model in MODELS:
                name = f"{key}-{model}.csv"
                jobs.append(
                    (snapshots[key]["sha"], f"model-output/{model}/{name}", name, True)
                )

        def one(args):
            rev, suffix, name, opt = args
            return name, acquire(
                rev, suffix, cache, name, existing.get("files", {}).get(name), opt
            )

        files = dict(pool.map(one, jobs))
    manifest = {
        "repository": UPSTREAM,
        "target_snapshot": REV,
        "weekly_snapshots": snapshots,
        "files": files,
    }
    if existing and existing != manifest:
        raise ValueError("source manifest differs")
    (out / "sources.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n"
    )
    # Keep source precision in each quantile. Incomplete or crossed distributions are represented for downstream auditing.
    quant = []
    aliases = set(STATES)
    for day in DATES:
        for model in MODELS:
            name = f"{day}-{model}.csv"
            if files[name].get("absent"):
                continue
            with (cache / name).open() as f:
                for r in csv.DictReader(f):
                    if (
                        r["target"] != TARGET
                        or r["output_type"] != "quantile"
                        or r["location"] not in aliases
                        or r["horizon"] not in ("0", "1", "2", "3")
                    ):
                        continue
                    if float(r["output_type_id"]) not in LEVELS:
                        continue
                    h = int(r["horizon"])
                    if (
                        r["reference_date"] != day.isoformat()
                        or r["target_end_date"]
                        != (day + timedelta(weeks=h)).isoformat()
                    ):
                        raise ValueError(name)
                    quant.append(
                        (
                            str(day),
                            r["location"],
                            h,
                            r["target_end_date"],
                            model,
                            r["output_type_id"],
                            r["value"],
                        )
                    )
    write_gzip(
        out / "forecasts.csv.gz",
        [
            "reference_date",
            "location",
            "horizon",
            "target_end_date",
            "model",
            "quantile",
            "value",
        ],
        quant,
    )
    vintages = []
    names = {}
    with (cache / "time-series.csv").open() as f:
        for r in csv.DictReader(f):
            end = r["target_end_date"]
            if (
                r["target"] != TARGET
                or r["location"] not in aliases
                or not (str(DATES[0]) <= end <= str(LAST_TARGET))
            ):
                continue
            if r["as_of"] <= end:
                continue
            names[r["location"]] = r["location_name"]
            vintages.append((r["location"], end, r["as_of"], r["observation"]))
    write_gzip(
        out / "vintages.csv.gz",
        ["location", "target_end_date", "as_of", "observation"],
        vintages,
    )
    (out / "jurisdictions.json").write_text(
        json.dumps(names, sort_keys=True, indent=2) + "\n"
    )
    print(
        f"{len(DATES)} time-stamped snapshots, {sum(not d.get('absent', False) for d in files.values())} source files, {len(quant):,} quantile rows, {len(vintages):,} target observations."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=ROOT / ".cache")
    p.add_argument("--out", type=Path, default=ROOT / "data")
    p.add_argument("--record-sources", action="store_true")
    a = p.parse_args()
    build(a.cache, a.out, a.record_sources)
