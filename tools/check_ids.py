#!/usr/bin/env python3
"""Check that every event in D.map (data.js) has a permanent unique `id`.
Usage: python3 tools/check_ids.py [path/to/data.js]   -> exit 0 = OK, 1 = problem."""
import json, re, sys
from pathlib import Path

path = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data.js")
src = path.read_text(encoding="utf-8")
data = json.loads(src[src.index("{"):].rstrip().rstrip(";"))
events = data.get("map", [])
problems = []
seen = {}
for i, e in enumerate(events):
    eid = e.get("id")
    label = f"#{i} {e.get('date')} {e.get('title')!r}"
    if not isinstance(eid, str) or not eid.strip():
        problems.append(f"missing id: {label}")
        continue
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", eid):
        problems.append(f"invalid id {eid!r} (use lowercase letters, digits and '-'): {label}")
    if eid in seen:
        problems.append(f"duplicate id {eid!r}: {seen[eid]} and {label}")
    seen.setdefault(eid, label)
if not events:
    problems.append("no events found in D.map")
for p in problems:
    print("FAIL", p)
print(f"{'OK' if not problems else 'FAILED'}: {len(events)} events, {len(seen)} unique ids, {len(problems)} problem(s)")
sys.exit(1 if problems else 0)
