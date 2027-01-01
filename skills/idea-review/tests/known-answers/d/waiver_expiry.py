import datetime
import pathlib
import re
import sys


def problem(text, today):
    """Return why this record fails, or None."""
    m = re.search(r"^review_by:\s*(\S+)\s*$", text, re.M)
    if not m:
        return "no review_by date"
    try:
        due = datetime.date.fromisoformat(m.group(1))
    except ValueError:
        return f"unreadable date: {m.group(1)}"
    return f"expired on {due}" if due < today else None


def main(folder):
    records = sorted(pathlib.Path(folder).glob("*.md"))
    if not pathlib.Path(folder).is_dir():
        print(f"{folder} is missing")
        return 1
    failed = False
    for path in records:
        why = problem(path.read_text(encoding="utf-8"), datetime.date.today())
        if why:
            failed = True
            print(f"{path}: {why}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
