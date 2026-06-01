"""ureka export — 导出知识库数据."""

import json
import os
import tarfile
import tempfile
from datetime import datetime

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress

from app.cli.utils import api_request

console = Console()


@click.command()
@click.option(
    "--format", "fmt",
    type=click.Choice(["markdown", "json"]),
    default="markdown",
    help="导出格式 (默认: markdown)",
)
@click.option("--output", "-o", default=".", help="输出目录 (默认: 当前目录)")
@click.option("--tag", default=None, help="仅导出指定标签的笔记")
@click.option("--category", default=None, help="仅导出指定分类的笔记")
def export_cmd(fmt: str, output: str, tag: str | None, category: str | None):
    """导出知识库数据.

    支持 Markdown 打包导出和 JSON 格式导出，可按标签或分类过滤.
    """
    try:
        # 获取笔记列表
        params: dict = {}
        if tag:
            params["tag_id"] = tag
        if category:
            params["category_id"] = category

        # 分页获取所有笔记
        all_notes = []
        page = 1
        page_size = 100

        with Progress() as progress:
            task = progress.add_task("[green]Fetching notes...", total=None)

            while True:
                resp = api_request(
                    "GET",
                    f"/notes?page={page}&page_size={page_size}",
                )
                data = resp.get("data", {})
                notes = data.get("items", [])
                all_notes.extend(notes)

                total = data.get("total", 0)
                if len(all_notes) >= total or len(notes) == 0:
                    break
                page += 1

            progress.update(task, completed=100, visible=False)

        if not all_notes:
            console.print(Panel("没有找到匹配的笔记.", border_style="yellow"))
            return

        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")

        if fmt == "markdown":
            _export_markdown(all_notes, output, timestamp)
        else:
            _export_json(all_notes, output, timestamp)

        console.print(
            Panel(
                f"✓ 成功导出 [bold]{len(all_notes)}[/bold] 条笔记",
                border_style="green",
            )
        )

    except Exception as e:
        console.print(Panel(f"✗ 导出失败: {e}", border_style="red"))
        raise SystemExit(1)


def _export_markdown(notes: list, output_dir: str, timestamp: str):
    """导出为 Markdown tar.gz 包."""
    os.makedirs(output_dir, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        notes_dir = os.path.join(tmpdir, "notes")
        os.makedirs(notes_dir, exist_ok=True)

        for note in notes:
            title = note.get("title", "untitled") or "untitled"
            # 清理文件名
            safe_name = "".join(c for c in title if c.isalnum() or c in " _-").strip()
            if not safe_name:
                safe_name = "untitled"
            filename = f"{safe_name}.md"

            content = note.get("content", "")
            filepath = os.path.join(notes_dir, filename)

            # 处理重名文件
            counter = 1
            base, ext = os.path.splitext(filename)
            while os.path.exists(filepath):
                filename = f"{base}_{counter}{ext}"
                filepath = os.path.join(notes_dir, filename)
                counter += 1

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)

        # 打包
        archive_name = f"ureka-export-{timestamp}.tar.gz"
        archive_path = os.path.join(output_dir, archive_name)
        with tarfile.open(archive_path, "w:gz") as tar:
            tar.add(notes_dir, arcname="notes")

        console.print(f"  📦 导出到: [link]{archive_path}[/link]")


def _export_json(notes: list, output_dir: str, timestamp: str):
    """导出为 JSON 文件."""
    os.makedirs(output_dir, exist_ok=True)

    filename = f"ureka-export-{timestamp}.json"
    filepath = os.path.join(output_dir, filename)

    export_data = {
        "exported_at": datetime.now().isoformat(),
        "note_count": len(notes),
        "notes": notes,
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(export_data, f, ensure_ascii=False, indent=2)

    console.print(f"  📄 导出到: [link]{filepath}[/link]")
