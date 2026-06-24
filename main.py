import argparse
import re
from typing import Any
import json
import requests

from call_function import available_functions, call_function
from prompts import system_prompt


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen3:4b"
MAX_ITERATIONS = 20


def clean_response(message: dict[str, Any]) -> str:
    content = message.get("content") or ""

    # When Ollama separates thinking properly, it appears in
    # message["thinking"], which we simply ignore.

    # Remove complete <think>...</think> sections.
    content = re.sub(
        r"<think\b[^>]*>.*?</think>",
        "",
        content,
        flags=re.DOTALL | re.IGNORECASE,
    )

    # Sometimes Qwen outputs the reasoning without an opening <think>
    # tag, but still includes the closing </think> tag.
    if re.search(r"</think>", content, flags=re.IGNORECASE):
        content = re.split(
            r"</think>",
            content,
            flags=re.IGNORECASE,
        )[-1]

    # Remove any unclosed <think> section.
    content = re.sub(
        r"<think\b[^>]*>.*$",
        "",
        content,
        flags=re.DOTALL | re.IGNORECASE,
    )
    
    # Remove verbose reasoning/prose that precedes actual responses
    # Match patterns like "Okay, let's...", "Wait, the...", "First, I...", "Let me...", etc.
    # These are common reasoning patterns that aren't needed in the output.
    reasoning_patterns = [
        r"^(Okay,?\s+let'?s?.*?(?=\n\n|\Z))",  # "Okay, let's..." blocks
        r"^(Wait,?\s+.*?\.(?:\s|$))",  # "Wait, ..." sentences
        r"^(First,?\s+.*?(?=\n\n|\Z))",  # "First, ..." blocks
        r"^(Let me\s+.*?(?=\n\n|\Z))",  # "Let me ..." blocks
        r"^(Hmm,?\s+.*?\.(?:\s|$))",  # "Hmm..." sentences
        r"^(So\s+.*?\.(?:\s|$))",  # "So ..." sentences at start
    ]
    
    for pattern in reasoning_patterns:
        content = re.sub(pattern, "", content, flags=re.MULTILINE | re.IGNORECASE)
    
    return content.strip()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate content using a local Ollama model."
    )
    parser.add_argument("user_prompt", type=str)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": system_prompt,
        },
        {
            "role": "user",
            "content": args.user_prompt,
        },
    ]

    if args.verbose:
        print("User prompt:", args.user_prompt)

    for _ in range(MAX_ITERATIONS):
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": messages,
                "tools": available_functions,
                "stream": False,
                "think": True,
            },
            timeout=300,
        )

        response.raise_for_status()
        result = response.json()

        if args.verbose:
            print("\nRAW RESPONSE:")
            print(json.dumps(result, indent=2))

        message = result.get("message")

        if message is None:
            raise RuntimeError("Ollama response did not contain a message")

        if args.verbose:
            thinking = message.get("thinking")
            if thinking:
                print("Model thinking:", thinking)

        # Preserve the assistant response, especially its tool calls.
        messages.append(message)

        function_calls = message.get("tool_calls") or []

        if not function_calls:
            # Reject text-only responses - agent must use functions to fix code
            content = clean_response(message)
            
            # If we get prose instead of function calls, force the agent to use functions
            if content and len(content) > 50:  # Meaningful prose detected
                if args.verbose:
                    print("\nRejecting text-only response. Forcing function calls...")
                
                messages.append({
                    "role": "user",
                    "content": (
                        "ERROR: You must use function calls to fix the code. "
                        "You cannot just explain - you must call write_file to apply the fix. "
                        "Retry with function calls."
                    ),
                })
                continue
            
            # Only accept if there's truly nothing left to do (empty final response after thinking removed)
            if not content:
                raise RuntimeError(
                    "The model produced no final response after "
                    "thinking was removed"
                )

            print("Final response:")
            print(content)
            return

        function_results: list[dict[str, Any]] = []

        for function_call in function_calls:
            function = function_call.get("function")

            if function is None:
                raise RuntimeError(
                    "Tool call did not contain a function"
                )

            function_call_result = call_function(
                function,
                verbose=args.verbose,
            )

            content = function_call_result.get("content")

            if content is None:
                raise RuntimeError(
                    "Function call result contained no response"
                )

            function_results.append(function_call_result)

            if args.verbose:
                print(f"-> {content}")

        messages.extend(function_results)

    print(
        f"Error: agent exceeded the maximum of "
        f"{MAX_ITERATIONS} iterations."
    )
    raise SystemExit(1)


if __name__ == "__main__":
    main()