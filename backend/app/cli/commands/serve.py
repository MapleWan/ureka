"""ureka serve — 启动 Web 服务."""

import click
from rich.console import Console
from rich.panel import Panel

console = Console()


@click.command()
@click.option("--host", default="0.0.0.0", help="绑定地址 (默认: 0.0.0.0)")
@click.option("--port", default=8000, type=int, help="监听端口 (默认: 8000)")
@click.option("--reload", is_flag=True, help="开发模式热重载")
def serve(host: str, port: int, reload: bool):
    """启动 ureka Web 服务."""
    import uvicorn

    console.print(
        Panel.fit(
            f"[bold]ureka[/bold] — 发现式个人知识库\n"
            f"Web UI:   [link]http://{host}:{port}[/link]\n"
            f"API Docs: [link]http://{host}:{port}/docs[/link]",
            title="🚀 Starting Server",
            border_style="green",
        )
    )

    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info",
    )
