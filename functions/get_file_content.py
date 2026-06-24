import os

from config import MAX_CHARS


def get_file_content(working_directory: str, file_path: str) -> str:
    """
    Read a file located within the permitted working directory.

    Args:
        working_directory: The permitted base directory.
        file_path: The file path relative to the working directory.

    Returns:
        The file contents or an error message.
    """
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(
            os.path.join(working_dir_abs, file_path)
        )

        valid_target_file = (
            os.path.commonpath([working_dir_abs, target_file])
            == working_dir_abs
        )

        if not valid_target_file:
            return (
                f'Error: Cannot read "{file_path}" as it is outside '
                f"the permitted working directory"
            )

        if not os.path.isfile(target_file):
            return (
                f'Error: File not found or is not a regular file: '
                f'"{file_path}"'
            )

        with open(target_file, "r", encoding="utf-8") as file:
            content = file.read(MAX_CHARS)

            if file.read(1):
                content += (
                    f'[...File "{file_path}" truncated at '
                    f"{MAX_CHARS} characters]"
                )

        return content

    except Exception as error:
        return f"Error: {error}"