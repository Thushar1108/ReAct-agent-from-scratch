class BadJSON(Exception): pass
class BadShape(Exception): pass

import json

def parse(text):
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise BadJSON(f"Reply is not valid JSON: {e}")
    if not isinstance(data, dict):
        raise BadShape("Reply must be a JSON object")

    has_action = "action" in data
    has_final = "final_answer" in data
    if has_action == has_final:
        raise BadShape("Reply needs 'action' with 'args', or 'final_answer', not both or neither")

    if has_final:
        return {"type": "final", "thought": data.get("thought", ""),
                "final_answer": data["final_answer"]}
    if not isinstance(data.get("args"), dict):
        raise BadShape("'args' must be a JSON object")
    return {"type": "tool", "thought": data.get("thought", ""),
            "action": data["action"], "args": data["args"]}
        
if __name__ == "__main__":
    with open("raw_outputs.jsonl") as f:
        for line in f:
            row = json.loads(line)
            try:
                print(row["question"], "->", parse(row["output"]))
            except (BadJSON, BadShape) as e:
                print(row["question"], "->", type(e).__name__, e)


        