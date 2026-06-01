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

    # 检查 AI Provider 可用性
    try:
        from app.cli.utils import api_request
        data = api_request("GET", "/users/me/preferences")
        prefs = data.get("data", {})
        ai_provider = prefs.get("ai_provider", "openai")

        console.print()
        console.print(
            f"[dim]AI Provider: {ai_provider} "
            f"(模型: {prefs.get('default_ai_model', 'gpt-4o-mini')})[/dim]"
        )
        if ai_provider == "openai":
            console.print(
                "[dim]提示: 确保服务器已配置 AI_API_KEY 环境变量。"
                "也可在 Web 设置页切换到 Ollama 本地模型。[/dim]"
            )
    except Exception:
        # 静默忽略——AI 配置检查失败不影响基础使用
        pass
