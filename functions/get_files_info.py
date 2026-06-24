import os


def get_files_info(working_directory: str, directory: str = ".") -> str:
    """
    List the immediate contents of a directory within the permitted
    working directory.

    Args:
        working_directory: The permitted base directory.
        directory: The directory to list, relative to the working directory.

    Returns:
        A formatted listing or an error message.
    """
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(
            os.path.join(working_dir_abs, directory)
        )

        valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir])
            == working_dir_abs
        )

        if not valid_target_dir:
            return (
                f'Error: Cannot list "{directory}" as it is outside '
                f"the permitted working directory"
            )

        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        files_info = []

        for item_name in os.listdir(target_dir):
            item_path = os.path.join(target_dir, item_name)
            item_size = os.path.getsize(item_path)
            item_is_dir = os.path.isdir(item_path)

            files_info.append(
                f"- {item_name}: "
                f"file_size={item_size} bytes, "
                f"is_dir={item_is_dir}"
            )

        return "\n".join(files_info)

    except Exception as error:
        return f"Error: {error}"