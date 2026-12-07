import json, os, re, time
from collections import Counter

import sys
if len(sys.argv) > 1 and sys.argv[1] == "lg":
    from langagent import run_agent_lg as run_agent
    tag = "lg"
else:
    from loop import run_agent
    tag = "own"

def first_number(text):
    m = re.search(r"-?\d+(?:\.\d+)?", str(text).replace(",", ""))
    return float(m.group()) if m else None

import unicodedata

def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return s.lower().replace(",", "").strip()

def numbers(text):
    return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", str(text).replace(",", ""))]

def is_correct(answer, task):
    if answer is None:
        return False
    if task["check"] == "number":
        return any(abs(n - float(task["answer"])) < 0.01 for n in numbers(answer))
    return norm(task["answer"]) in norm(answer)
with open("agent/tasks.jsonl") as f:
    tasks = [json.loads(line) for line in f]

results = []
for task in tasks:
    res = run_agent(task["question"])
    steps = res["steps"]
    results.append({
        "id": task["id"],
        "passed": res["status"] == "final" and is_correct(res["answer"], task),
        "status": res["status"],
        "answer": res["answer"],
        "n_steps": len(steps),
        "errors": [s["error"] for s in steps if s["error"]],
        "used_tool": any(s["parsed"] and s["parsed"]["type"] == "tool" for s in steps),
        "needs_tool": task["needs_tool"],
        "steps": steps,
    })

os.makedirs("runs", exist_ok=True)
path = f"runs/eval_{tag}_{time.strftime('%Y-%m-%d_%H%M')}.jsonl"
with open(path, "w") as f:
    for r in results:
        f.write(json.dumps(r) + "\n")

n = len(results)
print(f"success: {sum(r['passed'] for r in results)}/{n}")
print(f"avg steps: {sum(r['n_steps'] for r in results) / n:.1f}")
print(f"hit max_steps: {sum(r['status'] == 'max_steps' for r in results)}")
print("error labels:", dict(Counter(e for r in results for e in r["errors"])))
print("tool used when not needed:", sum(r["used_tool"] and r["needs_tool"] is False for r in results))
print("failed ids:", [r["id"] for r in results if not r["passed"]])
print("saved to", path)