"""Save a C++ solution and prepare its LeetCode practice note."""

import argparse
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from problems import PROBLEMS, PROBLEM_DIR, problem_url


REVIEW_INTERVALS = {
    "solo": ("自力", 7),
    "hint": ("ヒントあり", 3),
    "editorial": ("解説を見た", 1),
    "unfinished": ("未完", 1),
}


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


def make_note(number: int, slug: str, result: str | None) -> str:
    today = date.today()
    label, due = "", ""
    if result is not None:
        label, days = REVIEW_INTERVALS[result]
        due = str(today + timedelta(days=days))
    fields = {
        "# 問題番号とタイトル": f"# {number} {slug}",
        "公開問題:": f"公開問題: {problem_url(slug)}",
        "次回レビュー:": f"次回レビュー: {due}".rstrip(),
        "- 日付:": f"- 日付: {today}",
        "- 結果とヒントの有無:": f"- 結果とヒントの有無: {label}".rstrip(),
    }
    template = (PROBLEMS / "_template.md").read_text(encoding="utf-8").splitlines()
    for field in fields:
        if template.count(field) != 1:
            raise ValueError(f"leetcode/_template.md に {field!r} を 1 行置いてください。")
    return "\n".join(fields.get(line, line) for line in template) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int, help="LeetCode の問題番号")
    parser.add_argument("problem", help="問題 URL または slug")
    parser.add_argument("solution", help="C++ 解答ファイルのパス、または標準入力を読む -")
    parser.add_argument(
        "--result",
        choices=REVIEW_INTERVALS,
        help="自力 (solo)、ヒントあり (hint)、解説を見た (editorial)、未完 (unfinished)",
    )
    parser.add_argument("--commit", action="store_true", help="今回の解答とノートをコミットする")
    args = parser.parse_args()

    try:
        slug = get_slug(args.problem)
        name = f"{args.number}-{slug}"
        if PROBLEM_DIR.fullmatch(name) is None:
            raise ValueError("正の問題番号と、URL 末尾の slug を指定してください。")
        dest = PROBLEMS / name
        if dest.exists() or any(PROBLEMS.glob(f"{args.number}-*")):
            raise ValueError(f"問題 {args.number} は登録済みです。既存のファイルを確認してください。")
        source = sys.stdin.buffer.read() if args.solution == "-" else Path(args.solution).read_bytes()
        if not source.strip():
            raise ValueError("C++ 解答が空です。")
        note = make_note(args.number, slug, args.result)
        with TemporaryDirectory(dir=PROBLEMS, prefix=".record-") as directory:
            staged = Path(directory) / name
            staged.mkdir()
            (staged / "solution.cpp").write_bytes(source)
            (staged / "notes.md").write_text(note, encoding="utf-8")
            staged.rename(dest)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")

    path = dest.relative_to(PROBLEMS.parent)
    print(f"{path}/ に解答とノートを保存しました。", flush=True)
    if args.commit:
        try:
            subprocess.run(["git", "add", "--", str(path)], cwd=PROBLEMS.parent, check=True)
            message = f"practice: LeetCode {args.number} {slug}"
            subprocess.run(
                ["git", "commit", "--only", "-m", message, "--", str(path)],
                cwd=PROBLEMS.parent,
                check=True,
            )
        except (OSError, subprocess.CalledProcessError):
            parser.exit(1, f"保存済みの {path}/ を確認し、Git のエラーを解決してコミットしてください。\n")


if __name__ == "__main__":
    main()
