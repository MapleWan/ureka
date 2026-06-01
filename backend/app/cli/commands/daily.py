"""ureka daily — manage daily notes from the CLI."""

import os
import tempfile
import subprocess
from datetime import date

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from app.cli.utils import api_request

console = Console()


def _get_default_date() -> str:
    """Return today's date as YYYY-MM-DD."""
    return date.today().isoformat()


@click.command()
@click.argument("date_str", required=False, default=None)
@click.option("--content", "-c", help="Set note content (Markdown)")
@click.option("--mood", "-m", help="Set mood (happy, neutral, sad, excited, tired, anxious)")
@click.option("--edit", "-e", is_flag=True, help="Open in $EDITOR to edit")
def daily(date_str: str | None, content: str | None, mood: str | None, edit: bool):
    """Get or create a daily note for a specific date.

    DATE is optional and defaults to today (YYYY-MM-DD format).

    Examples:
        ureka daily                    # Show today's note
        ureka daily 2026-06-01         # Show note for June 1, 2026
        ureka daily -c "# My Day"      # Create note with content
        ureka daily -m happy           # Set mood
        ureka daily -e                 # Edit in $EDITOR
    """
    d = date_str or _get_default_date()

    # Validate date format
    try:
        parts = d.split("-")
        if len(parts) != 3:
            raise ValueError
        int(parts[0]), int(parts[1]), int(parts[2])
    except (ValueError, IndexError):
        console.print(f"[red]无效的日期格式: {d}，请使用 YYYY-MM-DD 格式[/red]")
        return

    # If creating/updating with content or mood
    if content is not None or mood is not None:
        payload = {}
        if content is not None:
            payload["content"] = content
        if mood is not None:
            payload["mood"] = mood

        resp = api_request("PUT", f"/daily?date={d}", json_data=payload)
        note = resp["data"]
        console.print(f"[green]✓[/green] Daily note saved for [bold]{d}[/bold]")
        if note.get("mood"):
            mood_map = {
                "happy": "😊", "neutral": "😐", "sad": "😢",
                "excited": "🎉", "tired": "😴", "anxious": "😰",
            }
            emoji = mood_map.get(note["mood"], "")
            console.print(f"  Mood: {emoji} {note['mood']}")
        return

    # Edit mode — open $EDITOR
    if edit:
        # Get existing note if any
        note = None
        try:
            resp = api_request("GET", f"/daily?date={d}")
            note = resp["data"]
        except Exception:
            pass

        current_content = note["content"] if note else ""
        current_mood = note.get("mood") if note else None

        # Create temp file with note content
        editor = os.environ.get("EDITOR", "vim")
        with tempfile.NamedTemporaryFile(
            mode="w+", suffix=".md", delete=False, encoding="utf-8"
        ) as f:
            # Add metadata header comments
            f.write(f"<!-- date: {d} -->\n")
            if current_mood:
                f.write(f"<!-- mood: {current_mood} -->\n")
            f.write("<!-- Edit the content below and save to update -->\n\n")
            f.write(current_content)
            temp_path = f.name

        try:
            subprocess.call([editor, temp_path])

            # Read back the edited content
            with open(temp_path, encoding="utf-8") as f:
                edited_content = f.read()

            # Strip metadata comments
            lines = edited_content.split("\n")
            content_lines = []
            in_metadata = True
            for line in lines:
                if in_metadata and (line.startswith("<!--") or line.strip() == ""):
                    if line.startswith("<!--"):
                        continue
                    # Empty line after metadata — skip
                else:
                    in_metadata = False
                    content_lines.append(line)
            new_content = "\n".join(content_lines).strip()

            if new_content != current_content:
                payload = {"content": new_content}
                if current_mood:
                    payload["mood"] = current_mood
                api_request("PUT", f"/daily?date={d}", json_data=payload)
                console.print(f"[green]✓[/green] Daily note updated for [bold]{d}[/bold]")
            else:
                console.print("[yellow]No changes made.[/yellow]")
        finally:
            os.unlink(temp_path)
        return

    # Display mode — fetch and show note
    try:
        resp = api_request("GET", f"/daily?date={d}")
        note = resp["data"]
    except Exception:
        note = None

    if not note:
        console.print(f"[yellow]日期 {d} 没有每日笔记。[/yellow]")
        console.print(f"使用 [bold]ureka daily {d} --content \"...\"[/bold] 创建笔记")
        console.print(f"或 [bold]ureka daily {d} --edit[/bold] 在编辑器中创建")
        return

    # Display the note
    mood_map = {
        "happy": "😊", "neutral": "😐", "sad": "😢",
        "excited": "🎉", "tired": "😴", "anxious": "😰",
    }
    mood_str = ""
    if note.get("mood"):
        emoji = mood_map.get(note["mood"], "")
        mood_str = f" 心情: {emoji} {note['mood']}"

    console.print(
        Panel(
            note["content"] or "(空)",
            title=f"[bold]{d}[/bold]{mood_str}",
            border_style="dim",
            padding=(1, 2),
        )
    )
