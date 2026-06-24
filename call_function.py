import json
from collections.abc import Callable
from typing import Any

from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.run_python_file import run_python_file
from functions.write_file import write_file


available_functions = [
    {
        "type": "function",
        "function": {
            "name": "get_files_info",
            "description": (
                "List files and directories at a path inside the project. "
                "Use this to inspect the project structure before deciding "
                "which files to read or modify."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": (
                            "Directory path relative to the project root. "
                            "Use '.' for the project root."
                        ),
                    },
                },
                "required": ["directory"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_file_content",
            "description": (
                "Read the complete contents of a project file. Read a file "
                "before modifying it so existing code is preserved."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": (
                            "File path relative to the project root."
                        ),
                    },
                },
                "required": ["file_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_python_file",
            "description": (
                "Execute a Python file inside the project. Use this after "
                "making changes to verify that the fix works."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": (
                            "Python file path relative to the project root."
                        ),
                    },
                    "args": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": (
                            "Optional command-line arguments passed to the "
                            "Python program."
                        ),
                    },
                },
                "required": ["file_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": (
                "APPLY CODE FIX: Write complete fixed content to a project file. "
                "This is the PRIMARY action for fixing bugs. "
                "Call this immediately when you identify a bug location. "
                "Do NOT describe the fix - call this function with the complete fixed file content."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": (
                            "File path relative to the project root."
                        ),
                    },
                    "content": {
                        "type": "string",
                        "description": (
                            "The complete new contents of the file. Include all existing code with the bug fix applied."
                        ),
                    },
                },
                "required": ["file_path", "content"],
            },
        },
    },
]


function_map: dict[str, Callable[..., str]] = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "run_python_file": run_python_file,
    "write_file": write_file,
}


def tool_response(
    function_name: str,
    response: dict[str, str],
) -> dict[str, Any]:
    return {
        "role": "tool",
        "tool_name": function_name,
        "content": json.dumps(response),
    }


def call_function(
    function_call: dict[str, Any],
    verbose: bool = False,
) -> dict[str, Any]:
    function_name = function_call.get("name") or ""
    raw_args = function_call.get("arguments") or {}

    if isinstance(raw_args, str):
        try:
            raw_args = json.loads(raw_args)
        except json.JSONDecodeError as error:
            return tool_response(
                function_name,
                {
                    "error": (
                        f"Invalid JSON arguments for {function_name}: {error}"
                    )
                },
            )

    if not isinstance(raw_args, dict):
        return tool_response(
            function_name,
            {
                "error": (
                    f"Arguments for {function_name} must be an object, "
                    f"not {type(raw_args).__name__}"
                )
            },
        )

    args = dict(raw_args)

    if verbose:
        print(f"Calling function: {function_name}({args})")
    else:
        print(f" - Calling function: {function_name}")

    function = function_map.get(function_name)

    if function is None:
        return tool_response(
            function_name,
            {"error": f"Unknown function: {function_name}"},
        )

    # Override anything supplied by the model.
    args["working_directory"] = "./calculator"

    try:
        function_result = function(**args)
    except Exception as error:
        return tool_response(
            function_name,
            {
                "error": (
                    f"{type(error).__name__} while calling "
                    f"{function_name}: {error}"
                )
            },
        )

    return tool_response(
        function_name,
        {"result": function_result},
    )