"""ureka tags — 标签管理命令."""

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from app.cli.utils import api_request

console = Console()


@click.group()
def tags():
    """管理标签."""
    pass


@tags.command("list")
def list_tags():
    """列出所有标签."""
    try:
        resp = api_request("GET", "/tags")
        data = resp.get("data", [])
        items = data if isinstance(data, list) else data.get("items", [])

        if not items:
            console.print("[dim]还没有标签. 使用 [bold]ureka tags add <name>[/bold] 创建.[/dim]")
            return

        table = Table(title="标签列表")
        table.add_column("名称", style="bold")
        table.add_column("颜色", justify="center")
        table.add_column("描述")
        table.add_column("笔记数", justify="right")

        for tag in items:
            color = tag.get("color", "#808080")
            table.add_row(
                tag.get("name", ""),
                f"[{color}]●[/{color}]",
                tag.get("description", "") or "-",
                str(tag.get("note_count", 0)),
            )

        console.print(table)

    except Exception as e:
        console.print(Panel(f"✗ 获取标签失败: {e}", border_style="red"))
        raise SystemExit(1)


@tags.command("add")
@click.argument("name")
@click.option("--color", default="#3B82F6", help="标签颜色 (默认: #3B82F6)")
@click.option("--description", default=None, help="标签描述")
def add_tag(name: str, color: str, description: str | None):
    """创建新标签."""
    try:
        body = {"name": name, "color": color}
        if description:
            body["description"] = description

        api_request("POST", "/tags", body)
        console.print(Panel(f"✓ 标签 [bold]{name}[/bold] 已创建", border_style="green"))

    except Exception as e:
        console.print(Panel(f"✗ 创建标签失败: {e}", border_style="red"))
        raise SystemExit(1)
