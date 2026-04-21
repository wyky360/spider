import json
from dataclasses import dataclass
from typing import Any


@dataclass
class Question:
    title: str
    options: list[dict[str, str]]
    answer: str
    analysis: str
    type: str


def parse_options(option_data: Any) -> list[dict[str, str]]:
    if not option_data:
        return []

    raw_options = option_data
    if isinstance(option_data, str):
        try:
            raw_options = json.loads(option_data)
        except json.JSONDecodeError as exc:
            raise ValueError("optionData 解析失败") from exc

    if not isinstance(raw_options, list):
        return []

    options: list[dict[str, str]] = []
    for index, item in enumerate(raw_options):
        if not isinstance(item, dict):
            continue

        key = (
            item.get("optionNo")
            or item.get("optionCode")
            or item.get("code")
            or item.get("key")
            or item.get("label")
            or chr(65 + index)
        )
        value = (
            item.get("optionContent")
            or item.get("content")
            or item.get("optionName")
            or item.get("name")
            or item.get("title")
            or item.get("value")
            or ""
        )
        options.append({str(key): str(value)})

    return options


def parse_question(item: dict[str, Any]) -> Question:
    return Question(
        title=str(item.get("title", "")),
        options=parse_options(item.get("optionData")),
        answer=str(item.get("answer", "")),
        analysis=str(item.get("analysis", "")),
        type=str(item.get("typeName") or item.get("type") or ""),
    )
