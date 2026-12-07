import json, sys
from collections import Counter

def label(r):
    if r["status"] == "final":
        return "wrong_final_answer"
    if any(e in ("BadJSON", "BadShape") for e in r["errors"]):
        return "format_break"
    calls = [(s["parsed"]["action"], json.dumps(s["parsed"]["args"], sort_keys=True))
             for s in r["steps"] if s["parsed"] and s["parsed"]["type"] == "tool"]
    if len(calls) >= 3 and len(set(calls[-3:])) == 1:
        return "repeats_failing_call" if r["steps"][-1]["error"] else "repeats_call_after_result"
    if r["needs_tool"] is False and r["used_tool"]:
        return "unneeded_tool_use"
    return "no_convergence"

rows = [json.loads(l) for l in open(sys.argv[1])]

if len(sys.argv) > 2:  # python analyze.py run.jsonl 13  -> print one trajectory
    r = next(r for r in rows if str(r["id"]) == sys.argv[2])
    for i, s in enumerate(r["steps"]):
        print(f"--- step {i}")
        print("raw:        ", s["raw"])
        print("observation:", s["observation"])
        print("error:      ", s["error"])
else:                  # python analyze.py run.jsonl -> label counts
    failed = [r for r in rows if not r["passed"]]
    labels = {r["id"]: label(r) for r in failed}
    print(Counter(labels.values()).most_common())
    for i, l in labels.items():
        print(i, l)