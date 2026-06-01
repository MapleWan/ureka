"""ureka CLI — entry point."""

import sys

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from app.cli.commands.setup import setup
from app.cli.commands.notes import notes
from app.cli.commands.search import search_cmd
from app.cli.commands.daily import daily
from app.cli.commands.serve import serve
from app.cli.commands.export import export_cmd
from app.cli.commands.tags import tags
from app.cli.commands.stats import stats
from app.cli.commands.discover import discover_group

console = Console()


@click.group(invoke_without_command=True)
@click.pass_context
def cli(ctx: click.Context):
    """ureka — 发现式个人知识库 CLI."""
    if ctx.invoked_subcommand is None:
        _show_tui()


def _show_tui():
    """交互式 TUI 主菜单."""
    menu_items = [
        ("📝", "新建笔记", "n", "notes new"),
        ("📋", "笔记列表", "l", "notes list"),
        ("🔍", "搜索笔记", "s", "search"),
        ("📅", "每日笔记", "d", "daily"),
        ("🏷️", "管理标签", "t", "tags list"),
        ("📊", "知识库统计", "st", "stats"),
        ("📤", "导出数据", "e", "export"),
        ("🔮", "随机邂逅", "dis", "discover discover"),
        ("🧭", "今日发现", "red", "discover rediscover"),
        ("⚙️", "配置", "cfg", "setup"),
        ("🚀", "启动服务", "sr", "serve"),
        ("❌", "退出", "q", None),
    ]

    table = Table(show_header=False, padding=(0, 2), expand=False)
    table.add_column("icon", width=3)
    table.add_column("label", width=16)
    table.add_column("key", width=6, style="dim")

    for icon, label, key, _ in menu_items:
        table.add_row(icon, f"[bold]{label}[/bold]", f"[dim]({key})[/dim]")

    panel = Panel(
        table,
        title="[bold]ureka[/bold] — 发现式个人知识库",
        subtitle="[dim]输入字母选择 · q 退出[/dim]",
        border_style="green",
        padding=(1, 2),
    )
    console.print(panel)

    # 交互循环
    key_map = {key: cmd for _, _, key, cmd in menu_items if cmd}

    while True:
        try:
            choice = click.prompt("", default="", show_default=False, prompt_suffix="> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]再见![/dim]")
            break

        if choice == "q":
            console.print("[dim]再见![/dim]")
            break

        if choice in key_map:
            cmd = key_map[choice]
            # 执行对应的 CLI 命令
            try:
                from click.testing import CliRunner
                runner = CliRunner()
                result = runner.invoke(cli, cmd.split())
                if result.output:
                    console.print(result.output.rstrip())
                if result.exception and not isinstance(result.exception, SystemExit):
                    console.print(f"[red]Error: {result.exception}[/red]")
            except Exception as e:
                console.print(Panel(f"✗ 执行失败: {e}", border_style="red"))
        else:
            console.print(f"[dim]未知选项: '{choice}'. 请输入菜单中的字母.[/dim]")


cli.add_command(setup)
cli.add_command(notes)
cli.add_command(search_cmd, name="search")
cli.add_command(daily, name="daily")
cli.add_command(serve, name="serve")
cli.add_command(export_cmd, name="export")
cli.add_command(tags, name="tags")
cli.add_command(stats, name="stats")
cli.add_command(discover_group, name="discover")


if __name__ == "__main__":
    # 无参数时显示 TUI
    if len(sys.argv) == 1:
        _show_tui()
    else:
        cli()
