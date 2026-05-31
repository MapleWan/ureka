"""ureka notes — create and edit notes from the CLI."""

import click
from rich.console import Console

from app.cli.utils import api_request

console = Console()


@click.group()
def notes():
    """Manage notes."""
    pass


@notes.command()
@click.argument("title", default="Untitled")
@click.option("--content", "-c", default="", help="Note content (Markdown)")
def new(title: str, content: str):
    """Create a new note."""
    data = api_request(
        "POST", "/notes", json_data={"title": title, "content": content}
    )
    note = data["data"]
    console.print(f"[green]✓[/green] Created note: [bold]{note['title']}[/bold]")
    console.print(f"  ID: {note['id']}")


@notes.command()
@click.argument("note_id")
@click.option("--title", "-t", help="New title")
@click.option("--content", "-c", help="New content (Markdown)")
def edit(note_id: str, title: str | None, content: str | None):
    """Edit a note by ID."""
    payload: dict = {}
    if title is not None:
        payload["title"] = title
    if content is not None:
        payload["content"] = content

    if not payload:
        console.print("[yellow]No changes specified.[/yellow]")
        return

    data = api_request("PUT", f"/notes/{note_id}", json_data=payload)
    note = data["data"]
    console.print(f"[green]✓[/green] Updated note: [bold]{note['title']}[/bold]")
