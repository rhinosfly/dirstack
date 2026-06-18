"""CLI interface for trasher."""

import logging
from pathlib import Path

import click

import stack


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
def cut(files: list[str]) -> None:
    """Move all given arguments to the stack."""
    # setup stack
    trash_folder = stack.get_stack()
    if len(files) == 0:
        logging.warning("no input files")
    # main logic
    for arg in files:
        arg_path = Path(arg)
        try:
            dst_path = stack.push_to_stack(arg_path, trash_folder)
        except FileNotFoundError as err:
            logging.warning("%s does not exist; skipping", err)
        except FileExistsError as err:
            logging.warning("%s already exists in trash", err)
        else:
            logging.info("%s -> %s", arg_path, dst_path)


@cli.command()
def paste() -> None:
    """Pop last stack item and move into cwd."""
    stack_path = stack.get_stack()
    try:
        stack.pop_from_stack(stack_path, Path.cwd())
    except stack.StackEmptyError:
        logging.warning("stack empty, no operation")


@cli.command()
def copy() -> None:
    """Unimplemented: Copy last stack item to cwd without removing from stack."""
    logging.error("unimplemented")
