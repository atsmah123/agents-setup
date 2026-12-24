#!/usr/bin/env python3
"""UserPromptSubmit hook: a session whose prompt starts with "Task 11-11: <name>" is named "11-11 <name>".

Without it the title is made up from the conversation and loses the task number. Only the first such prompt names the
session: one that already has a name (from here, /rename or --name) keeps it. Never blocks a prompt.
"""
import json
import re
import sys

try:
    data = json.load(sys.stdin)
    m = re.match(r"\s*Task (\d+(?:-\d+)+): *(.+?)(?=[.;]?\s*$|[.;]\s)", str(data.get("prompt", "")), re.M)
    try:
        with open(data.get("transcript_path") or "", encoding="utf-8", errors="replace") as f:
            named = any('"type":"custom-title"' in line[:200] for line in f)
    except OSError:
        named = False
    if m and not named:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                                 "sessionTitle": f"{m.group(1)} {m.group(2)}"[:70].strip()}}))
except Exception:  # a title is never worth a lost prompt
    pass
