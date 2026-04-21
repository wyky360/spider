import json
from pathlib import Path

INPUT_FILE = Path("questions.json")
OUTPUT_FILE = Path("questions_chaoxing.txt")


def clean_text(value: object) -> str:
    lines = str(value or "").replace("\t", " ").splitlines()
    return " ".join(line.strip() for line in lines if line.strip()).strip()


def normalize_answer(answer: str, question_type: str) -> str:
    value = clean_text(answer)

    if question_type == "判断题":
        mapping = {
            "T": "正确",
            "F": "错误",
            "TRUE": "正确",
            "FALSE": "错误",
            "正确": "正确",
            "错误": "错误",
        }
        return mapping.get(value.upper(), value)

    return value.replace(",", "").replace("，", "").replace(" ", "")


def format_options(options: list[dict[str, str]]) -> list[str]:
    lines: list[str] = []
    for item in options:
        for key, value in item.items():
            lines.append(f"{key}. {clean_text(value)}")
    return lines


def format_question(index: int, item: dict) -> str:
    question_type = clean_text(item.get("type", ""))
    title = clean_text(item.get("title", ""))
    lines = [f"{index}. {title}"]

    options = item.get("options", [])
    if isinstance(options, list):
        lines.extend(format_options(options))

    lines.append(f"答案：{normalize_answer(str(item.get('answer', '')), question_type)}")

    analysis = clean_text(item.get("analysis", ""))
    if analysis:
        lines.append(f"答案解析：{analysis}")

    return "\n".join(lines)


def main() -> None:
    try:
        questions = json.loads(INPUT_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise RuntimeError(f"未找到输入文件：{INPUT_FILE}")
    except json.JSONDecodeError as exc:
        raise RuntimeError("questions.json 解析失败") from exc

    if not isinstance(questions, list):
        raise RuntimeError("questions.json 格式错误，顶层应为列表")

    valid_questions = [item for item in questions if isinstance(item, dict)]
    content = "\n\n".join(
        format_question(index, item) for index, item in enumerate(valid_questions, start=1)
    )
    OUTPUT_FILE.write_text(content, encoding="utf-8")
    print(f"已生成 {OUTPUT_FILE}，共 {len(valid_questions)} 道题")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"转换失败: {exc}")
