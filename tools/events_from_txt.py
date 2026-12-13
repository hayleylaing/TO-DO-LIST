#!/usr/bin/env python3
"""Turn 'id|YYYY-MM-DDTHH:MM|SUMMARY' lines (timed events only) into events.json for build_week.py."""
import json, sys
out = []
for line in open(sys.argv[1]):
    line = line.strip()
    if not line: continue
    i, when, summary = line.split("|", 2)
    out.append({"id": i, "summary": summary, "start": {"dateTime": when + ":00"}})
json.dump(out, open(sys.argv[2], "w"), indent=1)
