"""ureka search — 搜索笔记命令。"""

import click
from rich.console import Console
from rich.table import Table
from rich.text import Text
from rich.panel import Panel

from app.cli.utils import load_config, api_request

console = Console()


@click.command()
@click.argument("query", required=True)
def search_cmd(query: str):
    """搜索笔记。

    QUERY: 搜索关键词（支持中文）。
    """
    config = load_config()
    if not config:
        console.print(
            "[red]错误: 尚未配置 CLI。[/red]\n"
            "请先运行 [bold]ureka setup[/bold] 配置服务器地址和 API Key。"
        )
        return

    # 发送搜索请求
    try:
        data = api_request("GET", f"/search?q={query}&page=1&page_size=20")
    except RuntimeError as e:
        console.print(f"[red]{e}[/red]")
        return

    search_data = data.get("data", {})
    items = search_data.get("items", [])
    total = search_data.get("total", 0)

    if not items:
        console.print()
        console.print(Panel(
            f"[dim]未找到与 '[bold]{query}[/bold]' 相关的笔记[/dim]",
            border_style="yellow",
        ))
        return

    # 构建 rich 表格
    table = Table(
        title=f"搜索: \"{query}\" （共 {total} 条结果）",
        title_style="bold",
        show_header=True,
        header_style="bold",
    )
    table.add_column("#", style="dim", width=3)
    table.add_column("标题", style="bold", no_wrap=True, max_width=40)
    table.add_column("摘要", max_width=60)
    table.add_column("字数", justify="right", width=6)
    table.add_column("标签", max_width=20)
    table.add_column("更新日期", justify="right", width=12)

    for idx, item in enumerate(items, 1):
        title = item.get("title", "Untitled")
        excerpt = item.get("excerpt", "")
        word_count = item.get("word_count", 0)
        tags = item.get("tags", [])
        updated_at = item.get("updated_at", "")

        # 格式化标签
        tag_str = ", ".join(t["name"] for t in tags[:3])
        if len(tags) > 3:
            tag_str += f" +{len(tags) - 3}"

        # 格式化日期
        try:
            date_str = updated_at[:10]  # YYYY-MM-DD
        except (TypeError, IndexError):
            date_str = "—"

        # 清理摘要中的 <mark> 标签用于终端显示
        clean_excerpt = excerpt.replace("<mark>", "").replace("</mark>", "")
        # 截断过长摘要
        if len(clean_excerpt) > 100:
            clean_excerpt = clean_excerpt[:100] + "..."

        # 为标签加颜色
        tag_text = Text(tag_str, style="dim")

        table.add_row(
            str(idx),
            title,
            clean_excerpt,
            str(word_count),
            tag_text,
            date_str,
        )

    console.print()
    console.print(table)

    # 翻页提示
    if total > 20:
        console.print(
            f"\n[dim]显示前 20 条，共 {total} 条结果。"
            f"在 Web UI 中查看更多：{config['server_url']}/search?q={query}[/dim]"
        )
