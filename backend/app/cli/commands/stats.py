"""ureka stats — 知识库统计."""

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.columns import Columns
from rich.text import Text

from app.cli.utils import api_request

console = Console()


@click.command()
def stats():
    """显示知识库统计信息."""
    try:
        # 获取笔记统计
        notes_resp = api_request("GET", "/notes?page=1&page_size=1")
        notes_total = notes_resp.get("data", {}).get("total", 0)

        # 获取标签
        tags_resp = api_request("GET", "/tags")
        tags_data = tags_resp.get("data", [])
        tags_list = tags_data if isinstance(tags_data, list) else tags_data.get("items", [])
        tags_count = len(tags_list)

        # 获取附件
        try:
            attach_resp = api_request("GET", "/attachments?page=1&page_size=1")
            attach_total = attach_resp.get("data", {}).get("total", 0)
        except Exception:
            attach_total = 0

        # ── 统计面板 ──
        stat_items = [
            Panel(f"[bold cyan]{notes_total:,}[/bold cyan]\n笔记总数", expand=True),
            Panel(f"[bold green]{tags_count:,}[/bold green]\n标签数", expand=True),
            Panel(f"[bold yellow]{attach_total:,}[/bold yellow]\n附件数", expand=True),
        ]

        console.print(
            Panel(
                Columns(stat_items, equal=True, expand=True),
                title="📊 知识库统计",
                border_style="green",
            )
        )

        # ── 标签云 ──
        if tags_list:
            # 取最多 20 个标签，按关联笔记数排序
            sorted_tags = sorted(
                tags_list, key=lambda t: t.get("note_count", 0), reverse=True
            )[:20]

            max_count = max(t.get("note_count", 0) for t in sorted_tags) if sorted_tags else 1

            tag_texts = []
            for tag in sorted_tags:
                count = tag.get("note_count", 0)
                # 根据数量调整大小和颜色
                ratio = count / max_count if max_count > 0 else 0.5
                size = max(1, int(ratio * 3 + 1))  # 1-4 级别

                color = tag.get("color", "#808080")
                name = tag.get("name", "")
                style = f"bold {color}" if size > 2 else color

                tag_texts.append(Text(f"  {name} ({count})  ", style=style))

            console.print(
                Panel(
                    Text("\n").join(tag_texts),
                    title="🏷️ 标签云",
                    border_style="blue",
                )
            )

    except Exception as e:
        console.print(Panel(f"✗ 获取统计失败: {e}", border_style="red"))
        raise SystemExit(1)
