import argparse

import requests

from call_function import available_functions
from prompts import system_prompt


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate content using a local Ollama model."
    )
    parser.add_argument("user_prompt", type=str)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    response = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "qwen3:4b",
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": args.user_prompt,
                },
            ],
            "tools": available_functions,
            "stream": False,
            "think": False,
        },
        timeout=300,
    )

    response.raise_for_status()
    result = response.json()

    message = result["message"]
    function_calls = message.get("tool_calls")

    if args.verbose:
        print("User prompt:", args.user_prompt)
        print("Prompt tokens:", result.get("prompt_eval_count", 0))
        print("Response tokens:", result.get("eval_count", 0))

    if function_calls:
        for function_call in function_calls:
            function = function_call["function"]
            print(
                f"Calling function: "
                f"{function['name']}({function.get('arguments', {})})"
            )
    else:
        print("Response text:", message.get("content", "").strip())


if __name__ == "__main__":
    main()