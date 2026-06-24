import os
import subprocess


def run_python_file(
    working_directory: str,
    file_path: str,
    args: list[str] | None = None,
) -> str:
    """
    Run a Python file located within the permitted working directory.

    Args:
        working_directory: The permitted base directory.
        file_path: The Python file to execute, relative to the working directory.
        args: Optional command-line arguments passed to the Python file.

    Returns:
        The process output or an error message.
    """
    try:
        working_dir_abs = os.path.abspath(working_directory)
        absolute_file_path = os.path.normpath(
            os.path.join(working_dir_abs, file_path)
        )

        valid_file_path = (
            os.path.commonpath([working_dir_abs, absolute_file_path])
            == working_dir_abs
        )

        if not valid_file_path:
            return (
                f'Error: Cannot execute "{file_path}" as it is outside '
                f"the permitted working directory"
            )

        if not os.path.isfile(absolute_file_path):
            return (
                f'Error: "{file_path}" does not exist or is not a regular file'
            )

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", absolute_file_path]

        if args is not None:
            command.extend(args)

        completed_process = subprocess.run(
            command,
            cwd=working_dir_abs,
            capture_output=True,
            text=True,
            timeout=30,
        )

        output_parts = []

        if completed_process.returncode != 0:
            output_parts.append(
                f"Process exited with code {completed_process.returncode}"
            )

        if completed_process.stdout:
            output_parts.append(f"STDOUT:\n{completed_process.stdout}")

        if completed_process.stderr:
            output_parts.append(f"STDERR:\n{completed_process.stderr}")

        if not completed_process.stdout and not completed_process.stderr:
            output_parts.append("No output produced")

        return "\n".join(output_parts)

    except Exception as error:
        return f"Error: executing Python file: {error}"