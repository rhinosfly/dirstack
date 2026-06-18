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
    """Push files to the stack and delete from CWD."""
    push_cli_wrapper(files, should_delete_original=True)


@cli.command()
@click.argument("files", nargs=-1)
def copy(files: list[str]) -> None:
    """Push files to the stack without touching CWD."""
    push_cli_wrapper(files, should_delete_original=False)


def push_cli_wrapper(files: list[str], should_delete_original: bool) -> None:
    """Push given files to stack.

    Wrapper around push_to_stack for both CLI push operations.
    """
    # setup stack
    trash_folder = stack.get_stack()
    if len(files) == 0:
        logging.warning("no input files")
    # main logic
    for arg in files:
        arg_path = Path(arg)
        try:
            dst_path = stack.push_to_stack(
                arg_path,
                trash_folder,
                should_delete_original,
            )
        except FileNotFoundError as err:
            logging.warning("%s does not exist; skipping", err)
        except FileExistsError as err:
            logging.warning("%s already exists in trash", err)
        else:
            logging.info("%s -> %s", arg_path, dst_path)


@cli.command()
def paste() -> None:
    """Copy last stack item into cwd without touching stack."""
    pop_cli_wrapper(should_delete_original=False)


@cli.command()
def pop() -> None:
    """Move stack item into cwd and delete from stack."""
    pop_cli_wrapper(should_delete_original=True)


def pop_cli_wrapper(should_delete_original: bool) -> None:
    """Pop file from stack.

    Wrapper around pop_from_stack for both CLI pop operations.
    """
    stack_path = stack.get_stack()
    try:
        result = stack.pop_from_stack(stack_path, Path.cwd(), should_delete_original)
    except stack.StackEmptyError:
        logging.warning("stack empty, no operation")
        return
    # process success case
    if not result.exists():
        logging.error("%s does not exist; something went wrong :(", result)
        return
    logging.info("created: %s", result)


@cli.command()
def peek() -> None:
    """UNIMPLEMENTED: Print last stack item; no changes to filesystem."""


def peek_all() -> None:
    """UNIMPLEMENTED: Print all stack items."""


@cli.command()
def clean() -> None:
    """UNIMPLEMENTED: Delete all non-stack items in stack directory."""


@cli.command()
def clear_all() -> None:
    """UNIMPLEMENTED: Delete all stack items."""
