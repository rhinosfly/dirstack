"""Core stack logic."""

import logging
import os
import shutil
from pathlib import Path


class StackEmptyError(Exception):
    """Raised when pop is called on empty stack."""


def get_stack() -> Path:
    """Get stack directory from OS and init if necesary.

    only implemented for windows
    """
    local = os.getenv("LOCALAPPDATA")
    if not local:
        message = "LOCALAPPDATA not found"
        raise NameError(message)
    trash_folder_name = "trasher"
    trash_folder = Path(local) / trash_folder_name
    trash_folder.mkdir(parents=True, exist_ok=True)
    return trash_folder


def push_to_stack(
    target_path: Path,
    stack_path: Path,
    should_delete_original: bool,
) -> Path:
    """Take given path and move it to the stack directory.

    returns destination path
    """
    # if target DNE, raise exeption
    if not target_path.exists():
        raise FileNotFoundError(target_path)
    # create container folder
    container_dir = get_next_stack_index(stack_path)
    # get destination path
    dst_path = container_dir / target_path.name
    # move file
    if should_delete_original:
        result_dst_path = shutil.move(target_path, dst_path)
    else:
        result_dst_path = shutil.copy2(target_path, dst_path)
    assert result_dst_path == dst_path  # shouldn't ever differ, but check just in case
    return dst_path


def get_last_stack_index(stack_path: Path) -> Path:
    """Read stack directory, and return index of last item.

    the last stack container is the alphabetically last file in the stack directory
    """
    # get files in stack
    stack_containers = list(stack_path.iterdir())
    # ignore non-digit folders
    stack_containers = filter(
        lambda f: f.name.isdecimal() and f.is_dir(),
        stack_containers,
    )
    # sort
    stack_containers = sorted(stack_containers, key=lambda f: f.stat().st_mtime)
    # err if empty
    if len(stack_containers) == 0:
        raise StackEmptyError
    # return last item
    return stack_containers[-1]


def get_next_stack_index(stack_path: Path) -> Path:
    """Read stack directory, create and return next logical stack conatiner.

    - defined as the last stack container name incremented by one
    """
    # get last container name, or return stack/1 if none
    try:
        last = get_last_stack_index(stack_path)
    except StackEmptyError:
        next_container = stack_path / "1"
    else:
        # return last name + 1
        next_container = last.parent / str(int(last.name) + 1)
    next_container.mkdir()
    return next_container


def pop_from_stack(
    stack_path: Path,
    dst_dir: Path,
    should_delete_original: bool,
) -> Path:
    """Pop last element from stack directory."""
    last_stack_container = get_last_stack_index(stack_path)
    stack_content = next(last_stack_container.iterdir())
    logging.debug(stack_content)
    dst_path = dst_dir / stack_content.name
    logging.debug(dst_path)
    # error if destination already exists
    if dst_path.exists():
        raise FileExistsError(dst_dir)
    # move to cwd
    if should_delete_original:
        result_dst_path = shutil.move(stack_content, dst_path)
        shutil.rmtree(last_stack_container)
    else:
        result_dst_path = shutil.copy2(stack_content, dst_path)
    assert isinstance(result_dst_path, Path)  # should aways be true if move succeeded
    assert dst_path == result_dst_path  # ditto
    return result_dst_path
