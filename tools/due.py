"""List LeetCode review candidates without showing their solutions."""

import argparse
import re
from datetime import date
from pathlib import Path


PROBLEMS = Path(__file__).resolve().parents[1] / "leetcode"
PROBLEM_DIR = re.compile(r"([1-9][0-9]*)-([a-z0-9]+(?:-[a-z0-9]+)*)")
REVIEW_LINE = re.compile(r"^次回レビュー:[ \t]*(.*)$", re.MULTILINE)


def parse_date(value: str) -> date:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError(f"YYYY-MM-DD で入力してください: {value!r}")
    return date.fromisoformat(value)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--on", metavar="YYYY-MM-DD", help="基準日（既定は今日）")
    args = parser.parse_args()
    try:
        today = parse_date(args.on) if args.on is not None else date.today()
    except ValueError as error:
        parser.error(str(error))

    scheduled = []
    unscheduled = []
    for note in sorted(PROBLEMS.glob("*/notes.md")):
        path = note.relative_to(PROBLEMS.parent)
        problem = PROBLEM_DIR.fullmatch(note.parent.name)
        if problem is None:
            parser.exit(1, f"{path}: 親フォルダは <番号>-<slug> 形式で指定してください。\n")
        number, slug = problem.groups()

        try:
            values = REVIEW_LINE.findall(note.read_text(encoding="utf-8"))
            if len(values) != 1:
                raise ValueError("「次回レビュー:」を 1 行だけ置いてください。")
            value = values[0].strip()
            due = parse_date(value) if value else None
        except (OSError, UnicodeError, ValueError) as error:
            parser.exit(1, f"{path}: {error}\n")

        link = f"https://leetcode.com/problems/{slug}/"
        if due is None:
            unscheduled.append((int(number), link))
        elif due <= today:
            scheduled.append((due, int(number), link))

    for due, number, link in sorted(scheduled):
        print(f"{due}\t#{number}\t{link}")
    for number, link in sorted(unscheduled):
        print(f"未設定\t#{number}\t{link}")
    if not scheduled and not unscheduled:
        print("復習候補はありません。")


if __name__ == "__main__":
    main()
