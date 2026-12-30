import pathlib
import sys

from lib.patterns import load_patterns


def main(repo):
    repo = pathlib.Path(repo)
    if not (repo / "runbooks").is_dir():
        print("runbooks/ is missing")
        return 1
    missing = []
    for doc in sorted((repo / "runbooks").glob("**/*.md")):
        text = doc.read_text(encoding="utf-8")
        for pattern in load_patterns():
            for path in pattern.findall(text):
                if not (repo / path).is_file():
                    missing.append(f"{doc}: {path}")
    print("\n".join(missing))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
