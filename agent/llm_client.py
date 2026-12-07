import requests
import json

def chatbro(messages, model="qwen2.5:1.5b", temperature=0):

    r = requests.post("http://localhost:11434/api/chat", json={
        "model": model,
        "messages": messages,   # [{"role": "user", "content": "..."}]
        "stream": False,
        "options": {"temperature": temperature, "seed": 0},
    })
    r.raise_for_status()
    return r.json()["message"]["content"]



questions = [
    "What is 17 * 23?",
    "What is 2 to the power of 10, plus 5?",
    "What is 144 divided by 12, times 7?",
    "A shirt costs 40 and is 15% off. What is the price?",
    "What is 999 + 1?",
    "What is the square root of 256?",
    "What is 3.14 times 2.5?",
    "What is 100 minus 37, plus 12?",
    "What color is the sky on a clear day?",
    "What is the capital of France?",
    "Name a city in Sao Paulo state, Brazil.",
    "What is the largest planet in our solar system?",
    "What is the evolution of the pokemon Pikachu?",
    "What is the chemical formula for water?",
    "How many moons does Mars have?",
    "What is the speed of light in vacuum?",
    "What is the boiling point of water in Celsius?",
    "Name a famous painting by Leonardo da Vinci.",
    "What is the currency of Japan?",
    "What is the tallest mountain in the world?",
]

system = """You are an assistant that can use tools. Reply with exactly one JSON object and nothing else.
            Format 1, to use a tool:
            {"thought": "<your reasoning>", "action": "<tool name>", "args": {<arguments>}}

            Format 2, to give the final answer:
            {"thought": "<your reasoning>", "final_answer": "<just the answer>"}

            Available tools:
            - calculator: evaluates a math expression. args: expression (string, Python syntax, use ** for powers)

            Rules:
            - Use a tool only when you need it. If you can answer directly, use Format 2.
            - Use only the tools listed above.
            - final_answer is only the answer, with no extra sentences.

            Examples:
            {"thought": "I need to calculate 5 + 2", "action": "calculator", "args": {"expression": "5+2"}}
            {"thought": "The capital of France is Paris", "final_answer": "Paris"}
    """ #tool-call prompt

