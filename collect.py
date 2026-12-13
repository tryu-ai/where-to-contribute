"""Aggregate public GitHub PR cohorts locally. No mutations, no personal data fields.
Requires gh in PATH with access to public GitHub.com GraphQL.
"""

from __future__ import annotations
import argparse
import datetime as dt
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time

BASE = Path(__file__).resolve().parent
WINDOWS = {"2026": ("2026-10-12", "2026-11-08"), "2025": ("2025-10-13", "2025-11-09")}
OUTSIDE = {"CONTRIBUTOR", "FIRST_TIME_CONTRIBUTOR", "FIRST_TIMER", "NONE"}
INSIDE = {"MEMBER", "COLLABORATOR", "OWNER"}
QUERY = """
query($q:String!, $c:String, $n:Int!) {
  rateLimit {cost remaining}
  search(query:$q,type:ISSUE,first:$n,after:$c) {
    issueCount pageInfo{hasNextPage endCursor}
    nodes { ... on PullRequest {
        number createdAt mergedAt isDraft authorAssociation author{__typename}
        additions deletions changedFiles repository{nameWithOwner isPrivate}
        reviews(first:20,states:[APPROVED,CHANGES_REQUESTED]) {
           totalCount nodes{state submittedAt author{__typename}}
        }
    } }
  }
}
"""
COLUMNS = ["group", "draft", "small", "review7", "m7", "m28", "n"]
LIMIT = 650


class Quota(Exception):
    pass


def todate(day):
    return dt.date.fromisoformat(day)


def utc(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(
        dt.timezone.utc
    )


def attr(a):
    if (a.get("author") or {}).get("__typename") != "User":
        return "other"
    assoc = a.get("authorAssociation")
    if assoc in OUTSIDE:
        return "outside"
    if assoc in INSIDE:
        return "team"
    return "unknown"


def bucket(a):
    group = attr(a)
    start = utc(a["createdAt"])

    def within(s, d):
        if not s:
            return False
        seconds = (utc(s) - start).total_seconds()
        return 0 <= seconds <= 86400 * d

    reviews = a["reviews"]
    eligible = any(
        r
        and r["state"] in {"APPROVED", "CHANGES_REQUESTED"}
        and (r.get("author") or {}).get("__typename") == "User"
        and within(r.get("submittedAt"), 7)
        for r in reviews["nodes"]
    )
    unobserved = reviews["totalCount"] > len(reviews["nodes"]) or any(
        not r for r in reviews["nodes"]
    )
    reviewed = 1 if eligible else -1 if unobserved else 0
    small = a["additions"] + a["deletions"] <= 100 and a["changedFiles"] <= 5
    return (
        group,
        int(a["isDraft"]),
        int(small),
        reviewed,
        int(within(a["mergedAt"], 7)),
        int(within(a["mergedAt"], 28)),
    )


class Client:
    def __init__(self, batch=75):
        self.earliest = 0.0
        self.batch = batch
        self.calls = 0

    def query(self, repo, lo, hi, cursor=None):
        query = f"repo:{repo} is:pr is:public created:{lo}..{hi} sort:created-asc"
        for attempt in range(3):
            if time.monotonic() < self.earliest:
                time.sleep(max(0, self.earliest - time.monotonic()))
            cmd = [
                "gh",
                "api",
                "graphql",
                "--hostname",
                "github.com",
                "-f",
                "query=" + QUERY,
                "-f",
                "q=" + query,
                "-F",
                f"n={self.batch}",
            ]
            if cursor:
                cmd.extend(["-f", "c=" + cursor])
            self.earliest = time.monotonic() + 3.25
            self.calls += 1
            try:
                x = subprocess.run(cmd, capture_output=True, timeout=45)
                msg = (x.stderr + x.stdout[:600]).decode("utf8", "replace")
                if re.search(
                    r"rate.limit exceeded|secondary rate limit|abuse detection|exceeded.*limit|resource limit|HTTP 429",
                    msg,
                    re.I,
                ):
                    raise Quota(
                        "Rate limit reached. Stop and use the documented reset time."
                    )
                if x.returncode:
                    raise ValueError("gh request failed")
                record = json.loads(x.stdout)
                if record.get("errors"):
                    raise ValueError("Incomplete GraphQL response")
                body = record["data"]
                if body["rateLimit"]["remaining"] < 200:
                    raise Quota("Reserve kept for other work")
                if not body["search"]:
                    raise ValueError("Missing public search")
                return body["search"]
            except (subprocess.TimeoutExpired, ValueError, KeyError, TypeError):
                if attempt == 2:
                    raise
                time.sleep(4 * (attempt + 1))
        raise ValueError("retry exhausted")


def collect(client, repo, lo, hi):
    first = client.query(repo, lo, hi)
    total = first["issueCount"]
    if total > LIMIT and lo < hi:
        middle = lo + (hi - lo) // 2
        left = collect(client, repo, lo, middle)
        right = collect(client, repo, middle + dt.timedelta(days=1), hi)
        if len(left) + len(right) != total or left.keys() & right.keys():
            raise ValueError(
                f"Search interval does not reconcile ({total} vs {len(left)} + {len(right)})"
            )
        return {**left, **right}
    if total > 1000:
        raise ValueError("More than 1,000 PRs on a single day. Interval unsupported.")
    result = {}
    page = first
    cursors = set()
    while True:
        if page["issueCount"] != total:
            raise ValueError("Results changed while paginating")
        for a in page["nodes"]:
            if (
                not a
                or a["repository"]["isPrivate"]
                or a["repository"]["nameWithOwner"].lower() != repo.lower()
            ):
                raise ValueError("Wrong or non-public repository")
            if not lo <= utc(a["createdAt"]).date() <= hi:
                raise ValueError("Search returned a submission outside the window")
            key = a["number"]
            if key in result:
                raise ValueError("Unexpected repeated pull request")
            result[key] = bucket(a)
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
        if not cursor or cursor in cursors:
            raise ValueError("Unexpected cursor")
        cursors.add(cursor)
        page = client.query(repo, lo, hi, cursor)
    if len(result) != total:
        raise ValueError(f"Could only reconcile {len(result)} of {total}")
    return result


def collect_one(client, repo, group, period):
    lo, hi = map(todate, WINDOWS[period])
    raw = collect(client, repo, lo, hi)
    table = Counter(raw.values())
    return dict(
        repo=repo,
        area=group,
        year=period,
        window=list(WINDOWS[period]),
        observed=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        columns=COLUMNS,
        counts=[[*k, v] for k, v in sorted(table.items())],
        total=len(raw),
    )


def config():
    for line in (BASE / "plan.sha256").read_text().splitlines():
        key, name = line.split()
        if hashlib.sha256((BASE / name).read_bytes()).hexdigest() != key:
            raise ValueError("Check the frozen research plan")
    return json.loads((BASE / "repositories.json").read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--repo", action="append", help="Restrict to selected public repos in the list"
    )
    parser.add_argument("--year", choices=WINDOWS)
    parser.add_argument(
        "--batch", type=int, default=75, choices=range(10, 101), metavar="10..100"
    )
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    client = Client(args.batch)
    failed = []
    items = config()
    if args.repo and set(args.repo) - {r for g in items.values() for r in g}:
        raise ValueError("Repository not in the public list")
    for group, names in items.items():
        for repo in names:
            if args.repo and repo not in args.repo:
                continue
            for period in WINDOWS:
                if args.year and period != args.year:
                    continue
                p = args.out / (repo.replace("/", "--") + "__" + period + ".json")
                if p.exists():
                    continue
                try:
                    data = collect_one(client, repo, group, period)
                    tmp = p.with_suffix(".tmp")
                    tmp.write_text(
                        json.dumps(data, ensure_ascii=False, sort_keys=True) + "\n"
                    )
                    tmp.replace(p)
                    print(
                        client.calls,
                        repo,
                        period,
                        data["total"],
                        "complete",
                        flush=True,
                    )
                except Quota as e:
                    raise SystemExit(str(e)) from None
                except (
                    ValueError,
                    KeyError,
                    TypeError,
                    subprocess.TimeoutExpired,
                ) as error:
                    failed.append((repo, period))
                    reason = (
                        str(error)[:86]
                        if type(error) == ValueError
                        else type(error).__name__
                    )
                    print(client.calls, repo, period, "SKIP", reason, flush=True)
                    if len(failed) >= 5:
                        raise SystemExit("Inspect search results before continuing")
    if failed:
        raise SystemExit("Review " + str(failed))
    print("Complete. Calls in this session", client.calls)


if __name__ == "__main__":
    main()
