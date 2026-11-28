import re
from pathlib import Path


PROBLEMS = Path(__file__).resolve().parents[1] / "leetcode"
PROBLEM_DIR = re.compile(r"([1-9][0-9]*)-([a-z0-9]+(?:-[a-z0-9]+)*)")
REVIEW_LINE = re.compile(r"^次回レビュー:[ \t]*(.*)$", re.MULTILINE)
ATTEMPT_DATE = "- 日付:"


def problem_url(slug: str) -> str:
    return f"https://leetcode.com/problems/{slug}/"
