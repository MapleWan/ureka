"""CLI utilities — config management and HTTP client."""

import json
import os
from pathlib import Path

import requests

CONFIG_DIR = Path.home() / ".ureka"
CONFIG_FILE = CONFIG_DIR / "config"


def load_config() -> dict | None:
    """Load CLI configuration from ~/.ureka/config."""
    if not CONFIG_FILE.exists():
        return None
    try:
        return json.loads(CONFIG_FILE.read_text())
    except (json.JSONDecodeError, IOError):
        return None


def save_config(server_url: str, api_key: str) -> None:
    """Save CLI configuration to ~/.ureka/config."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    config = {"server_url": server_url.rstrip("/"), "api_key": api_key}
    CONFIG_FILE.write_text(json.dumps(config, indent=2))


def api_request(method: str, path: str, json_data: dict | None = None) -> dict:
    """Make an authenticated API request to the ureka server."""
    config = load_config()
    if not config:
        raise RuntimeError("Not configured. Run 'ureka setup' first.")

    url = f"{config['server_url']}/api/v1{path}"
    headers = {
        "Authorization": f"Bearer {config['api_key']}",
        "Content-Type": "application/json",
    }

    if method == "GET":
        resp = requests.get(url, headers=headers)
    elif method == "POST":
        resp = requests.post(url, headers=headers, json=json_data)
    elif method == "PUT":
        resp = requests.put(url, headers=headers, json=json_data)
    elif method == "DELETE":
        resp = requests.delete(url, headers=headers)
    else:
        raise ValueError(f"Unsupported method: {method}")

    data = resp.json()
    if not resp.ok or data.get("code") != 0:
        raise RuntimeError(f"API error: {data.get('message', 'Unknown error')}")
    return data
