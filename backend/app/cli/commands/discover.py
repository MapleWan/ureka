"""ureka discover / rediscover / ask — AI 发现与对话命令。"""

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from app.cli.utils import api_request, load_config

console = Console()


@click.group(name="discover")
def discover_group():
    """AI 发现与对话命令。"""
    pass


@discover_group.command(name="discover")
@click.option("--count", "-c", default=1, type=int, help="返回笔记数量（1-5）")
def discover(count: int):
    """随机邂逅一篇笔记。

    从你的知识库中加权随机选择一篇笔记，
    越久未编辑的笔记越容易被选中。
    """
    _check_config()

    try:
        data = api_request("GET", f"/discovery/random?count={count}")
        items = data.get("data", {}).get("items", [])

        if not items:
            console.print("[dim]知识库还是空的，快去写第一篇笔记吧！[/dim]")
            return

        for item in items:
            panel = Panel(
                f"[bold]{item['title']}[/bold]\n\n"
                f"{item.get('excerpt', '')}\n\n"
                f"[dim]已遗忘 {item['forgotten_days']} 天 · "
                f"{item['word_count']} 字 · "
                f"最后编辑: {item['updated_at'][:10]}[/dim]",
                title="🎲 随机邂逅",
                border_style="yellow",
                padding=(1, 2),
            )
            console.print(panel)
            console.print()

    except Exception as e:
        console.print(f"[red]错误: {e}[/red]")


@discover_group.command(name="rediscover")
def rediscover():
    """今日发现榜单。

    返回 3-5 篇混合加权推荐的笔记，
    遗忘得越久、标签越丰富的笔记越可能上榜。
    """
    _check_config()

    try:
        data = api_request("GET", "/discovery/rediscover")
        items = data.get("data", {}).get("items", [])

        if not items:
            console.print("[dim]笔记数量不足，多写几篇再来发现吧！[/dim]")
            return

        table = Table(
            title="📋 今日重发现",
            show_header=True,
            header_style="bold yellow",
            border_style="yellow",
        )
        table.add_column("#", width=3, style="dim")
        table.add_column("标题", width=30)
        table.add_column("遗忘天数", width=10, justify="center")
        table.add_column("推荐理由", width=20)

        for i, item in enumerate(items, 1):
            table.add_row(
                str(i),
                item["title"][:30],
                f"[yellow]{item['forgotten_days']}[/yellow] 天",
                f"[dim]{item['reason']}[/dim]",
            )

        console.print(table)

    except Exception as e:
        console.print(f"[red]错误: {e}[/red]")


@discover_group.command(name="ask")
@click.argument("question", required=True)
def ask(question: str):
    """向知识库提问。

    基于 RAG 检索增强生成，从你的笔记中找到相关内容后回答。

    示例: ureka discover ask "什么是 Docker Compose？"
    """
    _check_config()

    try:
        # 创建会话
        session_data = api_request("POST", "/chat/sessions", {"title": question[:30]})
        session_id = session_data["data"]["id"]

        # 发送消息并获取回复（非流式，通过 HTTP）
        # 由于 RAG 对话需要 WebSocket 流式，这里用简化方式：直接获取检索结果
        console.print("[yellow]🔍 正在搜索知识库...[/yellow]")

        # 使用语义搜索获取相关笔记
        search_data = api_request(
            "POST",
            "/search/semantic",
            {"query": question, "top_k": 5},
        )
        search_items = search_data.get("data", {}).get("items", [])

        if not search_items:
            console.print(Panel(
                "知识库中暂无相关内容。\n\n请尝试用不同的关键词提问。",
                title="🤖 AI 回答",
                border_style="blue",
            ))
            return

        # 展示搜索到的相关笔记
        console.print()
        table = Table(
            title="📄 找到以下相关笔记",
            show_header=True,
            header_style="bold green",
            border_style="green",
        )
        table.add_column("#", width=3, style="dim")
        table.add_column("标题", width=40)
        table.add_column("相关度", width=10, justify="center")

        for i, item in enumerate(search_items, 1):
            score = item.get("similarity_score", 0)
            table.add_row(
                str(i),
                item["title"][:40],
                f"[green]{score:.0%}[/green]",
            )

        console.print(table)
        console.print()
        console.print("[dim]提示: 使用 Web 端的 AI Chat 功能获得完整的 RAG 对话体验。[/dim]")

    except Exception as e:
        console.print(f"[red]错误: {e}[/red]")


def _check_config():
    """检查 CLI 是否已配置。"""
    if not load_config():
        raise click.UsageError("请先执行 'ureka setup' 配置服务器连接。")
