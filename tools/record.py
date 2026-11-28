"""Prepare a LeetCode workspace or commit it after you write your notes."""

import argparse
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from problems import ATTEMPT_DATE, PROBLEMS, PROBLEM_DIR, REVIEW_LINE, problem_url


REVIEW_INTERVALS = {
    "solo": ("自力", 7),
    "hint": ("ヒントあり", 3),
    "editorial": ("解説を見た", 1),
    "unfinished": ("未完", 1),
}
ATTEMPT_HEADING = "## 初回の試行"
RESULT_FIELD = "- 結果とヒントの有無:"


def get_slug(value: str) -> str:
    if "://" not in value:
        return value
    url = urlsplit(value)
    parts = url.path.split("/")
    if (
        url.scheme not in {"http", "https"}
        or url.netloc not in {"leetcode.com", "www.leetcode.com"}
        or len(parts) < 3
        or parts[1] != "problems"
    ):
        raise ValueError("LeetCode の問題 URL または slug を指定してください。")
    return parts[2]


def make_note(template: str, number: int, slug: str) -> str:
    fields = {
        "# 問題番号とタイトル": f"# {number} {slug}",
        "公開問題:": f"公開問題: {problem_url(slug)}",
    }
    lines = template.splitlines()
    for field in fields:
        if lines.count(field) != 1:
            raise ValueError(f"leetcode/_template.md に {field!r} を 1 行置いてください。")
    return "\n".join(fields.get(line, line) for line in lines) + "\n"


def attempt_lines(note: str) -> list[str]:
    visible = re.sub(r"<!--.*?(?:-->|\Z)", "", note, flags=re.DOTALL)
    _, found, section = visible.partition(f"\n{ATTEMPT_HEADING}\n")
    if not found:
        return []
    return [line.strip() for line in section.split("\n## ", 1)[0].splitlines()]


def complete_note(note: str, template: str, result: str | None) -> str:
    prompts = {line.rstrip(":：").rstrip() for line in attempt_lines(template)}
    memo = any(
        line.rstrip(":：").rstrip() not in prompts
        and not line.startswith((ATTEMPT_DATE, "- 所要時間:", RESULT_FIELD, "#"))
        and line.strip("-*+>:： \t")
        for line in attempt_lines(note)
    )
    if not memo:
        raise ValueError(f"notes.md の「{ATTEMPT_HEADING[3:]}」に自分のメモを 1 行以上書いてください。")
    if len(REVIEW_LINE.findall(note)) != 1:
        raise ValueError("notes.md に「次回レビュー:」を 1 行置いてください。")

    today = date.today()
    fields = {ATTEMPT_DATE: str(today)}
    if result is not None:
        label, days = REVIEW_INTERVALS[result]
        fields.update({"次回レビュー:": str(today + timedelta(days=days)), RESULT_FIELD: label})
    for field, value in fields.items():
        note = re.sub(
            rf"^{re.escape(field)}[ \t]*$", lambda _: f"{field} {value}", note,
            count=1, flags=re.MULTILINE,
        )
    return note


def prepare(dest: Path, source: bytes, note: str) -> None:
    with TemporaryDirectory(dir=PROBLEMS, prefix=".record-") as directory:
        staged = Path(directory) / dest.name
        staged.mkdir()
        (staged / "solution.cpp").write_bytes(source)
        (staged / "notes.md").write_text(note, encoding="utf-8")
        staged.rename(dest)


def commit_solution(dest: Path, message: str) -> None:
    root = PROBLEMS.parent
    paths = [str((dest / name).relative_to(root)) for name in ("solution.cpp", "notes.md")]
    subprocess.run(["git", "add", "--", *paths], cwd=root, check=True)
    subprocess.run(["git", "commit", "--only", "-m", message, "--", *paths], cwd=root, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int, help="LeetCode の問題番号")
    parser.add_argument("problem", help="問題 URL または slug")
    parser.add_argument(
        "solution", nargs="?",
        help="既存の C++ 解答を取り込む場合のパス、または標準入力を読む -（省略時は空で作成）",
    )
    parser.add_argument(
        "--result",
        choices=REVIEW_INTERVALS,
        help="コミット時の結果。自力 (solo)、ヒントあり (hint)、解説を見た (editorial)、未完 (unfinished)",
    )
    parser.add_argument("--commit", action="store_true", help="今回の解答とノートをコミットする")
    args = parser.parse_args()
    if args.commit and args.solution is not None:
        parser.error("解答の取り込みとコミットは別々に行ってください。")
    if args.result is not None and not args.commit:
        parser.error("--result は --commit と一緒に使ってください。")

    try:
        slug = get_slug(args.problem)
        name = f"{args.number}-{slug}"
        if PROBLEM_DIR.fullmatch(name) is None:
            raise ValueError("正の問題番号と、URL 末尾の slug を指定してください。")
        dest = PROBLEMS / name
        path = dest.relative_to(PROBLEMS.parent)
        template = (PROBLEMS / "_template.md").read_text(encoding="utf-8")

        if args.commit:
            if not dest.is_dir():
                raise ValueError(f"{path}/ を先に --commit なしで作ってください。")
            if not (dest / "solution.cpp").read_bytes().strip():
                raise ValueError(f"{path}/solution.cpp に解答を書いてください。")
            note_path = dest / "notes.md"
            note = note_path.read_text(encoding="utf-8")
            completed = complete_note(note, template, args.result)
            if completed != note:
                note_path.write_text(completed, encoding="utf-8")
            commit_solution(dest, f"practice: LeetCode {args.number} {slug}")
            return

        if dest.exists() or any(PROBLEMS.glob(f"{args.number}-*")):
            raise ValueError(f"問題 {args.number} は登録済みです。既存のファイルを確認してください。")
        source = b""
        if args.solution == "-":
            source = sys.stdin.buffer.read()
        elif args.solution is not None:
            source = Path(args.solution).read_bytes()
        if args.solution is not None and not source.strip():
            raise ValueError("取り込む C++ 解答が空です。")
        prepare(dest, source, make_note(template, args.number, slug))
    except subprocess.CalledProcessError:
        parser.exit(1, f"{path}/ のファイルを確認し、Git のエラーを解決して再実行してください。\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")

    print(f"{path}/solution.cpp と notes.md を用意しました。")


if __name__ == "__main__":
    main()
