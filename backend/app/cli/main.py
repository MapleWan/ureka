"""ureka CLI — entry point."""

import click

from app.cli.commands.setup import setup
from app.cli.commands.notes import notes


@click.group()
def cli():
    """ureka — 发现式个人知识库 CLI"""
    pass


cli.add_command(setup)
cli.add_command(notes)


if __name__ == "__main__":
    cli()
