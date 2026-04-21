import json
from pathlib import Path
from typing import Any

from config import REQUEST_CONFIG_FILE

REQUEST_HAR_FILE = Path("request.har")
TARGET_PATH = "/exam/question-bank-brushes/start-brush"
SKIP_HEADER_NAMES = {
    "content-length",
    "host",
    "connection",
}
PREFERRED_HEADER_ORDER = [
    "user-token",
    "source",
    "content-type",
    "origin",
    "referer",
    "accept",
    "accept-language",
    "accept-encoding",
    "user-agent",
]
CANONICAL_HEADER_NAMES = {
    "content-type": "Content-Type",
    "origin": "Origin",
    "referer": "Referer",
}


def _parse_headers(raw_headers: list[dict[str, Any]]) -> dict[str, str]:
    headers: dict[str, str] = {}
    for item in raw_headers:
        name = str(item.get("name", "")).strip()
        value = str(item.get("value", "")).strip()
        if name.startswith(":"):
            continue
        if name.lower() in SKIP_HEADER_NAMES:
            continue
        if name and value:
            headers[name] = value
    return headers


def _parse_payload(post_data: dict[str, Any]) -> dict[str, Any]:
    text = str(post_data.get("text", "")).strip()
    if not text:
        return {}

    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise RuntimeError("request.har 中的请求体不是合法 JSON") from exc

    if not isinstance(payload, dict):
        raise RuntimeError("request.har 中的请求体格式错误，顶层应为 JSON 对象")

    return payload

def _build_saved_headers(headers: dict[str, str]) -> dict[str, str]:
    lowered = {name.lower(): value for name, value in headers.items()}
    saved_headers: dict[str, str] = {}

    for name in PREFERRED_HEADER_ORDER:
        value = lowered.get(name, "").strip()
        if not value:
            continue
        output_name = CANONICAL_HEADER_NAMES.get(name, name)
        saved_headers[output_name] = value

    return saved_headers


def load_request_from_har(har_file: Path) -> tuple[str, dict[str, str], dict[str, Any]]:
    try:
        har_data = json.loads(har_file.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise RuntimeError("request.har 解析失败") from exc

    entries = har_data.get("log", {}).get("entries", [])
    if not isinstance(entries, list):
        raise RuntimeError("request.har 格式错误，未找到 log.entries")

    target_request: dict[str, Any] | None = None
    for entry in entries:
        request = entry.get("request", {})
        method = str(request.get("method", "")).upper()
        request_url = str(request.get("url", ""))
        if method == "POST" and TARGET_PATH in request_url:
            target_request = request

    if target_request is None:
        raise RuntimeError("request.har 中未找到目标接口请求")

    headers = _parse_headers(target_request.get("headers", []))
    payload = _parse_payload(target_request.get("postData", {}))
    request_url = str(target_request.get("url", "")).strip()

    if not request_url:
        raise RuntimeError("request.har 中未找到目标请求 url")
    if not payload:
        raise RuntimeError("request.har 中未找到目标请求 payload")

    return request_url, headers, payload


def sync_request_config_from_har() -> Path | None:
    if REQUEST_CONFIG_FILE.exists():
        return None

    if not REQUEST_HAR_FILE.exists():
        return None

    url, headers, payload = load_request_from_har(REQUEST_HAR_FILE)
    saved_headers = _build_saved_headers(headers)
    token = saved_headers.get("user-token", "")
    saved_config = {
        "url": url,
        "token": token,
        "headers": saved_headers,
        "payload": payload,
    }
    REQUEST_CONFIG_FILE.write_text(
        json.dumps(saved_config, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return REQUEST_CONFIG_FILE
