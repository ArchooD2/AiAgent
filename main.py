import argparse
import re

import requests

from prompts import system_prompt


parser = argparse.ArgumentParser(
    description="Generate content using a local Ollama model."
)
parser.add_argument("user_prompt", type=str)
parser.add_argument("--verbose", action="store_true")

args = parser.parse_args()

response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "qwen3:4b",
        "system": system_prompt,
        "prompt": f"{args.user_prompt} /no_think",
        "stream": False,
        "options": {
            "temperature": 0,
        },
    },
    timeout=300,
)

response.raise_for_status()
result = response.json()

text = result["response"]

# Remove leaked Qwen reasoning, including an unclosed opening tag.
text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
text = re.sub(r"^.*?</think>", "", text, flags=re.DOTALL)
text = text.strip()

if args.verbose:
    print("User prompt:", args.user_prompt)
    print("Prompt tokens:", result.get("prompt_eval_count", 0))
    print("Response tokens:", result.get("eval_count", 0))

print("Response text:", text)