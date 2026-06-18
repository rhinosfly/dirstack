"""Single file script for trasher."""

import logging
import os
import shutil
from pathlib import Path

import click


@click.group()
def cli() -> None:
    """Manipulate a global stack of files."""
    # cli entry point
    # uses click to call subfunctions
    init()


def init() -> None:
    """Just logging for now."""
    logging.basicConfig(format="%(levelname)s: %(message)s", level=logging.DEBUG)


@cli.command()
@click.argument("files", nargs=-1)
def cut(files: tuple[str]) -> None:
    """Move all given arguments to the stack."""
    # setup logging
    logger = logging.getLogger()
    # setup stack
    trash_folder = get_stack()
    if len(files) == 0:
        logger.warning("no input files")
    # main logic
    for arg in files:
        arg_path = Path(arg)
        try:
            dst_path = push_to_stack(arg_path, trash_folder)
        except FileNotFoundError as err:
            logger.warning("%s does not exist; skipping", err)
        except FileExistsError as err:
            logger.warning("%s already exists in trash", err)
        else:
            logger.info("%s -> %s", arg_path, dst_path)


@cli.command()
def paste() -> None:
    """Pop last stack item and move into cwd."""
    stack_path = get_stack()
    try:
        pop_from_stack(stack_path, Path.cwd())
    except StackEmptyError:
        logging.warning("stack empty, no operation")


@cli.command()
def copy() -> None:
    """Unimplemented: Copy last stack item to cwd without removing from stack."""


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


def push_to_stack(target_path: Path, stack_path: Path) -> Path:
    """Take given path and move it the stack directory.

    returns destination path
    """
    # if target DNE, raise exeption
    if not target_path.exists():
        raise FileNotFoundError(target_path)
    # create container folder
    container_dir = get_next_stack_container(stack_path)
    # get destination path
    dst_path = container_dir / target_path.name
    # move file
    result_dst_path = shutil.move(target_path, dst_path)
    assert result_dst_path == dst_path  # shouldn't ever differ, but check just in case
    return dst_path


def get_last_stack_container(stack_path: Path) -> Path:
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


def get_next_stack_container(stack_path: Path) -> Path:
    """Read stack directory, create and return next logical stack conatiner.

    - defined as the last stack container name incremented by one
    """
    # get last container name, or return stack/1 if none
    try:
        last = get_last_stack_container(stack_path)
    except StackEmptyError:
        next_container = stack_path / "1"
    else:
        # return last name + 1
        next_container = last.parent / str(int(last.name) + 1)
    next_container.mkdir()
    return next_container


class StackEmptyError(Exception):
    """Raised when pop is called on empty stack."""


def pop_from_stack(stack_path: Path, dst_dir: Path) -> Path:
    """Pop last element from stack directory."""
    last_stack_container = get_last_stack_container(stack_path)
    stack_content = next(last_stack_container.iterdir())
    logging.debug(stack_content)
    dst_path = dst_dir / stack_content.name
    logging.debug(dst_path)
    # error if destination already exists
    if dst_path.exists():
        raise FileExistsError(dst_dir)
    # move to cwd
    result_dst_path = shutil.move(stack_content, dst_path)
    # delete item
    shutil.rmtree(last_stack_container)
    assert isinstance(result_dst_path, Path)  # should aways be true if move succeeded
    assert dst_path == result_dst_path  # ditto
    return result_dst_path


if __name__ == "__main__":
    cli()
