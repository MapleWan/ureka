"""ureka setup — interactive configuration command."""

import click
from rich.console import Console
from rich.panel import Panel

from app.cli.utils import load_config, save_config

console = Console()


@click.command()
def setup():
    """Configure ureka CLI with server URL and API key."""
    console.print(Panel.fit(
        "[bold]ureka[/bold] — CLI Setup",
        border_style="blue",
    ))

    existing = load_config()
    if existing:
        console.print(
            f"[yellow]Configuration already exists:[/yellow]"
        )
        console.print(f"  Server: {existing['server_url']}")
        console.print(f"  API Key: {existing['api_key'][:15]}...")
        if not click.confirm("Overwrite existing configuration?"):
            console.print("[dim]Setup cancelled.[/dim]")
            return

    console.print()
    console.print(
        "To get an API Key:\n"
        "  1. Open the ureka Web UI\n"
        "  2. Go to Settings → API Keys\n"
        "  3. Create a new key and copy it\n"
    )

    server_url = click.prompt(
        "Server URL",
        default="http://localhost:8000",
        show_default=True,
    )

    api_key = click.prompt(
        "API Key",
        hide_input=False,
    )

    save_config(server_url, api_key)
    console.print()
    console.print("[green]✓ Configuration saved to ~/.ureka/config[/green]")
