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
    pop_from_stack(stack_path, Path.cwd())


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
    # make destination path
    dst_path = stack_path / target_path.name
    # if dst already exists, raise error
    if dst_path.exists():
        raise FileExistsError(dst_path)
    # move file
    result_dst_path = shutil.move(target_path, dst_path)
    assert result_dst_path == dst_path  # shouldn't ever differ, but check just in case
    return dst_path


class StackEmptyError(Exception):
    """Raised when pop is called on empty stack."""


def pop_from_stack(stack_path: Path, dst_dir: Path) -> Path:
    """Pop last element from stack directory."""
    # get logger
    # get stack elements
    stack_children = list(stack_path.iterdir())
    # error if empty
    if len(list(stack_children)) == 0:
        raise StackEmptyError
    # sort
    sorted_children = sorted(stack_children, key=lambda f: f.stat().st_mtime)
    # get last element
    last_modified = sorted_children[-1]
    dst_path = dst_dir / last_modified.name
    # error if destination already exists
    if dst_path.exists():
        raise FileExistsError(dst_dir)
    # move to cwd
    result_dst_path = shutil.move(last_modified, dst_path)
    assert isinstance(result_dst_path, Path)  # should aways be true if move succeeded
    assert dst_path == result_dst_path  # ditto
    return result_dst_path


if __name__ == "__main__":
    cli()
