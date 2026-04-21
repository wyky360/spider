import json
from pathlib import Path
from typing import Any

REQUEST_CONFIG_FILE = Path("request_config.json")


def load_request_config() -> tuple[str, dict[str, str], dict[str, Any]]:
    if not REQUEST_CONFIG_FILE.exists():
        raise RuntimeError(
            "未找到 request_config.json，请先放置 request.har 后运行，或手动创建 request_config.json"
        )

    try:
        config_data = json.loads(REQUEST_CONFIG_FILE.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise RuntimeError("request_config.json 解析失败") from exc

    if not isinstance(config_data, dict):
        raise RuntimeError("request_config.json 格式错误，顶层应为 JSON 对象")

    url = str(config_data.get("url", "")).strip()
    token = str(config_data.get("token", "")).strip()
    payload = config_data.get("payload", {})
    headers = config_data.get("headers", {})

    if not url:
        raise RuntimeError("request_config.json 缺少 url")
    if not isinstance(payload, dict):
        raise RuntimeError("request_config.json 中的 payload 必须是 JSON 对象")
    if not isinstance(headers, dict):
        raise RuntimeError("request_config.json 中的 headers 必须是 JSON 对象")

    cleaned_headers: dict[str, str] = {}
    for name, value in headers.items():
        key = str(name).strip()
        item_value = str(value).strip()
        if key and item_value:
            cleaned_headers[key] = item_value

    if token and "user-token" not in {key.lower() for key in cleaned_headers}:
        cleaned_headers["user-token"] = token

    return url, cleaned_headers, payload
