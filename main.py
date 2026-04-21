import json
from dataclasses import asdict
from pathlib import Path

from client import fetch_questions
from models import parse_question

OUTPUT_FILE = Path("questions.json")


def main() -> None:
    raw_questions = fetch_questions()
    questions = [asdict(parse_question(item)) for item in raw_questions]
    OUTPUT_FILE.write_text(
        json.dumps(questions, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"已保存 {len(questions)} 道题到 {OUTPUT_FILE}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"运行失败: {exc}")
