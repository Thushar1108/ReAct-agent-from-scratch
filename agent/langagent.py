import operator
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END

from llm_client import chatbro
from loop import PROMPT
from parser import parse, BadJSON, BadShape
from tools import run_tool, ToolNotFound, BadArgs, BadExpression

class State(TypedDict):
    messages: Annotated[list, operator.add] 
    steps: Annotated[list, operator.add]
    n: int
    status: str
    answer: str | None
    max_steps: int

def model_step(state):
    reply = chatbro(state["messages"])
    new_messages = [{"role": "assistant", "content": reply}]
    parsed, error = None, None
    try:
        parsed = parse(reply)
        if parsed["type"] == "final":
            return {
                "messages": new_messages,
                "steps": [{"raw": reply, "parsed": parsed, "observation": None, "error": None}],
                "n": state["n"] + 1,
                "status": "final",
                "answer": parsed["final_answer"],
            }
        observation = f"Tool result: {run_tool(parsed['action'], parsed['args'])}"

    except (BadJSON, BadShape, ToolNotFound, BadArgs, BadExpression) as e:
        error = type(e).__name__
        observation = f"Error ({error}): {e}"

    new_messages.append({"role": "user", "content": observation})
    return {
        "messages": new_messages,
        "steps": [{"raw": reply, "parsed": parsed, "observation": observation, "error": error}],
        "n": state["n"] + 1,
    }

def route(state):
    if state["status"] == "final" or state["n"] >= state["max_steps"]:
        return "end"
    return "again"

graph = StateGraph(State)
graph.add_node("model_step", model_step)
graph.add_edge(START, "model_step")
graph.add_conditional_edges("model_step", route, {"again": "model_step", "end": END})
app = graph.compile()

def run_agent_lg(question, max_steps=8):
    out = app.invoke(
        {"messages": [{"role": "system", "content": PROMPT},
                      {"role": "user", "content": question}],
         "steps": [], "n": 0, "status": "running", "answer": None, "max_steps": max_steps},
        {"recursion_limit": max_steps + 5},
    )
    status = "final" if out["status"] == "final" else "max_steps"
    return {"status": status, "answer": out["answer"], "steps": out["steps"]}

if __name__ == "__main__":
    print(run_agent_lg("What is area of a circle with radius 5?"))