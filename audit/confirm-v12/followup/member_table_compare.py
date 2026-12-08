#!/usr/bin/env python3
"""Follow-up to finding N10 of the confirm check of v11 and v12: compares the snapshot's member table with the same table in the
congress pack's public copy at its release and with the pack's working file. Read-only.
Arguments: 1 the snapshot's file (data/inputs/congress/research/members_network.csv); 2 the public copy's file at commit c8b3e2b
(research/members_network.csv of the repository anthropic-network-money-congress); 3 the pack's working file, or '-' when not at hand."""
import hashlib
import re
import sys
from collections import Counter

snap, pub = (open(p, encoding="utf-8").read() for p in sys.argv[1:3])
h = lambda t: hashlib.sha256(t.encode("utf-8")).hexdigest()
print("snapshot    sha256", h(snap))
print("public copy sha256", h(pub))
if sys.argv[3] != "-":
    work = open(sys.argv[3], encoding="utf-8").read()
    print("pack's working file sha256", h(work), "| equal to the snapshot's:", work == snap)
a, b = snap.split("\n"), pub.split("\n")
print("lines", len(a), len(b))
assert len(a) == len(b)
diff = [(x, y) for x, y in zip(a, b) if x != y]
stamp = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ")
only_stamp = sum(1 for x, y in diff if stamp.sub("", x) == stamp.sub("", y))
print("lines that differ", len(diff), "| equal once the build stamp is taken out", only_stamp)
print("stamps on the snapshot's differing lines   ", dict(Counter(m for x, y in diff for m in stamp.findall(x) if m not in y)))
print("stamps on the public copy's differing lines", dict(Counter(m for x, y in diff for m in stamp.findall(y) if m not in x)))
print("control: one cell changed in a copy of the snapshot is seen:", stamp.sub("", a[5] + "x") != stamp.sub("", b[5]))
print("RESULT", "same rows and cells; the build stamp differs" if diff and only_stamp == len(diff) else ("same bytes" if not diff else "rows or cells differ"))
