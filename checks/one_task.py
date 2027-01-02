#!/usr/bin/env python3
"""A pull request names one task, and may write only the ADR which that task names.

python3 -I one_task.py BASE    with PR, GITHUB_REPOSITORY and GH_TOKEN set, inside a clone whose HEAD is the pull request

The description needs exactly one line that says "Task: #12". Issue 12 must be open and opened by the code owner.
If the pull request adds an ADR or changes an ADR's text, the issue's title must end with [ADR short-title].
Only the title counts, because GitHub's list of events says who last renamed an issue. That must be the owner too.
Run it from the main branch, or a pull request could edit its own check. Exit 0: passes. Exit 1: fails.
"""
import json, os, re, subprocess, sys

SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def api(path):
    return json.loads(subprocess.run(["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/{path}"],
                                     capture_output=True, text=True, check=True).stdout)


def owner(base):
    """The one account that CODEOWNERS on BASE names for every file."""
    found = re.findall(r"^\*[ \t]+@([\w-]+)[ \t]*$", git("show", f"{base}:.github/CODEOWNERS"), re.M)
    if len(found) != 1:
        raise ValueError("CODEOWNERS must name one account for *")
    return found[0]


def renames(number):
    found, page = [], 1
    while True:
        more = api(f"issues/{number}/events?per_page=100&page={page}")
        found += [e for e in more if e["event"] == "renamed"]
        if len(more) < 100:
            return sorted(found, key=lambda e: e["id"])
        page += 1


def adr_text(commit, path):
    """An ADR without its status line, or None if it isn't there."""
    if not git("ls-tree", "--name-only", commit, "--", path).strip():
        return None
    return [x for x in git("show", f"{commit}:{path}").split("\n") if not x.startswith("- **Status:**")]


def written_adrs(base):
    """Every ADR this pull request adds or rewrites. A change to only the status line, or a deletion, doesn't count."""
    start = git("merge-base", base, "HEAD").strip()
    changed = git("diff", "--no-renames", "--name-only", "-z", start, "HEAD", "--", "docs/adr").split("\0")[:-1]
    return [p for p in changed if adr_text("HEAD", p) not in (None, adr_text(start, p))]


def check(base):
    boss = owner(base)
    body = re.sub(r"<!--.*?(-->|\Z)", "", api(f"pulls/{os.environ['PR']}")["body"] or "", flags=re.S)
    tasks = re.findall(r"^[ \t]*Task:[ \t]*(.*?)[ \t\r]*$", body, re.M | re.I)
    if len(tasks) != 1 or not re.fullmatch(r"#[1-9][0-9]*", tasks[0]):
        return [f'the description needs exactly one line like "Task: #12", naming one issue; found {tasks or "none"}']
    number = tasks[0][1:]
    issue = api(f"issues/{number}")
    if "pull_request" in issue:
        return [f"#{number} is a pull request, not an issue"]
    problems = []
    if issue["state"] != "open":
        problems.append(f"task #{number} is closed")
    if issue["user"]["login"] != boss:
        problems.append(f"task #{number} was opened by {issue['user']['login']}; only {boss} can open a task")
    renamed = renames(number)
    if renamed and (renamed[-1]["actor"] or {}).get("login") != boss:
        problems.append(f"the title of task #{number} was last changed by someone other than {boss}")
    named = re.search(rf"\[ADR ({SLUG})\]$", issue["title"].strip())
    written = written_adrs(base)
    if len(written) > 1:
        problems.append(f"one task covers one ADR, and this writes {len(written)}: {', '.join(written)}")
    for path in written:
        if not named or not re.fullmatch(rf"docs/adr/\d{{4}}-{named.group(1)}\.md", path):
            problems.append(f"task #{number} doesn't cover {path}; its title must end with [ADR short-title], matching the file name")
    return problems


if __name__ == "__main__":
    try:
        found = check(sys.argv[1])
    except Exception as e:  # fail closed
        found = [f"check error: {e!r}"]
    print("\n".join("FAIL: " + x for x in found) or "PASS")
    sys.exit(1 if found else 0)
