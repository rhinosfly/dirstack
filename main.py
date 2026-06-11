"""Single file script for trasher."""

import logging
import os
import shutil
import sys
from pathlib import Path


def main() -> None:
    """Move all given arguments to trash directory."""
    logging.basicConfig(format="%(levelname)s: %(message)s", level=logging.DEBUG)
    logger = logging.getLogger()
    trash_folder = get_trash_folder()
    args = sys.argv[1:]
    if len(args) == 0:
        logger.warning("no input files")
    for arg in args:
        arg_path = Path(arg)
        try:
            dst_path = push_to_stack(arg_path, trash_folder)
        except FileNotFoundError as err:
            logger.warning("%s does not exist; skipping", err)
        except FileExistsError as err:
            logger.warning("%s already exists in trash", err)
        else:
            logger.info("%s -> %s", arg_path, dst_path)


def get_trash_folder() -> Path:
    """Get trash folder from OS and init if necesary."""
    local = os.getenv("LOCALAPPDATA")
    if not local:
        message = "LOCALAPPDATA not found"
        raise NameError(message)
    trash_folder_name = "trasher"
    trash_folder = Path(local) / trash_folder_name
    trash_folder.mkdir(parents=True, exist_ok=True)
    return trash_folder


def push_to_stack(target_path: Path, stack_path: Path) -> Path:
    """Take given path and move it the stack directory.

    returns destination path
    """
    # if target DNE, raise exeption
    if not target_path.exists():
        raise FileNotFoundError(target_path)
    # make destination path
    dst_path = stack_path / target_path.name
    # if dst already exists, raise error
    if dst_path.exists():
        raise FileExistsError(dst_path)
    # move file
    result_dst_path = shutil.move(target_path, dst_path)
    assert result_dst_path == dst_path
    return dst_path


def pop_from_stack(stack_path: Path) -> None:
    """Pop last element from stack directory."""


if __name__ == "__main__":
    main()
