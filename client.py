from typing import Any

import requests

from config import load_request_config
from request_loader import sync_request_config_from_har


def fetch_questions() -> list[dict[str, Any]]:
    sync_request_config_from_har()
    url, headers, payload = load_request_config()
    response = requests.post(url, headers=headers, json=payload, timeout=30)
    response.encoding = "utf-8"

    if response.status_code != 200:
        raise RuntimeError(
            f"请求失败，status_code={response.status_code}，响应内容：{response.text[:200]}"
        )

    try:
        result = response.json()
    except ValueError as exc:
        raise RuntimeError("响应 JSON 解析失败") from exc

    data = result.get("data", result)
    questions = data.get("questions") if isinstance(data, dict) else None
    if not isinstance(questions, list):
        raise RuntimeError("响应中未找到 questions 列表")

    return questions
