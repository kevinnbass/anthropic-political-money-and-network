#!/usr/bin/env python3
"""Follow-up to the wording point on 'filings on file Nov. 26' (claims M10 and D01 of the confirm check of v11 and v12): the days
the project saved its FEC report files. Reads a list made by one `find` over the project's folder of saved report files
(lines: file time in seconds since 1970, a space, the path) and prints how many were saved before 2026-11-27T00:00:00Z, with the
earliest and the latest of those times in UTC. Read-only. Argument: the list."""
import sys
from datetime import datetime, timezone

times = sorted(float(l.split(" ", 1)[0]) for l in open(sys.argv[1], encoding="utf-8") if l.strip())
u = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
limit = datetime(2026, 11, 27, tzinfo=timezone.utc).timestamp()
assert times and all(t < limit for t in times)
print("report files saved before 2026-11-27T00:00:00Z:", len(times))
print("earliest", u(times[0]), "| latest of them", u(times[-1]))
