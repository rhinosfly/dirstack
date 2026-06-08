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
        if not Path(arg).exists():
            message = f"{arg} does not exist; skipping"
            logger.warning(message)
            continue
        dst = trash_folder / Path(arg).name
        if dst.exists():
            message = f"{arg} already exists in trash"
            logger.warning(message)
            continue
        dst = shutil.move(arg, trash_folder)
        message = f"{arg} -> {dst}"
        logger.info(message)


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


if __name__ == "__main__":
    main()
