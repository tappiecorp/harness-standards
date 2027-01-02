#!/usr/bin/env python3
"""A pull request has one task, and may write only the ADR which that task names.

python3 -I one_task.py BASE    with PR, GITHUB_REPOSITORY and GH_TOKEN set, inside a clone whose HEAD is the pull request

The task is an open issue, opened by the code owner. Either its title says [PR 51], with this pull request's number, or
the description has exactly one line that says "Task: #12". If both are there, they must name the same issue.
If the pull request adds an ADR or changes an ADR's text, the issue's title must end with [ADR short-title].
The issue's description needs the task form's fields: What is wanted, Why and Done when. Every Done when line ends with
"review" (the owner looks) or "check: NAME", where NAME is a check that the main branch requires, so GitHub blocks the
merge until it passes. The owner must be the last one who renamed the issue or edited its description.
Run it from the main branch, or a pull request could edit its own check. Exit 0: passes. Exit 1: fails.
"""
import json, os, re, subprocess, sys

SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
# As in .github/ISSUE_TEMPLATE/task.yml. Only the last may be empty.
LABELS = ("What is wanted", "Why", "Done when", "Out of scope")
DESCRIPTION = """query($owner: String!, $name: String!, $number: Int!) {
  repository(owner: $owner, name: $name) { issue(number: $number) { body lastEditedAt editor { login } } } }"""


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def gh(*args):
    return json.loads(subprocess.run(["gh", "api", *args], capture_output=True, text=True, check=True).stdout)


def api(path):
    return gh(f"repos/{os.environ['GITHUB_REPOSITORY']}/{path}")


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


def required_checks(base):
    """The checks that GitHub wants to pass before anything merges into BASE."""
    rules = api(f"rules/branches/{base.removeprefix('origin/')}?per_page=100")
    return {c["context"] for r in rules if r["type"] == "required_status_checks"
            for c in r["parameters"]["required_status_checks"]}


def has_words(text):
    """Text holds a letter or digit, not counting HTML tags and codes such as &nbsp;."""
    return re.search(r"[^\W_]", re.sub(r"<[^<>]*>|&#?\w+;", "", text)) is not None


def result_problem(line, required):
    """What is wrong with one Done when line, or None."""
    if mark := re.search(r"\s[(*`]*review[)*`.]*$", line, re.I):  # first, so that a result may say "health check: fine"
        result = line[:mark.start()]
    elif mark := re.search(r"\bcheck[*`]*:", line, re.I):
        result, name = line[:mark.start()], line[mark.end():].strip(' \t`*".')
        if name not in required:
            return f'names "{name}", which the main branch doesn\'t require; use review, or one of: {", ".join(sorted(required))}'
    else:
        return 'must end with "review" or "check: NAME"'
    return None if has_words(result) else "has a mark but no result"


def description_problems(number, boss, base):
    """What is wrong with the task's description. Only GraphQL says who edited it, and it gives the text with it."""
    name = os.environ["GITHUB_REPOSITORY"].split("/")
    issue = gh("graphql", "-f", f"query={DESCRIPTION}", "-f", f"owner={name[0]}", "-f", f"name={name[1]}",
               "-F", f"number={number}")["data"]["repository"]["issue"]
    problems = []
    if issue["lastEditedAt"] and (issue["editor"] or {}).get("login") != boss:
        problems.append(f"the description of task #{number} was last edited by someone other than {boss}")
    if html := re.search(r"<(?!https?://)[a-z/!?]", issue["body"], re.I):  # the owner must see all that is read here
        problems.append(f'the description of task #{number} holds "{html[0]}", the start of HTML, which can hide text')
    fields, here = {}, None
    for line in (x.strip() for x in issue["body"].splitlines()):
        label = " ".join(re.findall(r"[^\W_]+", line)).lower()
        if label not in (x.lower() for x in LABELS):
            fields.setdefault(here, []).append(line)
        elif line.removeprefix("### ") not in LABELS or not line.startswith("### ") or line[4:] in fields:
            problems.append(f'task #{number} has the line "{line}"; each field needs one heading, exactly as in the task form')
        else:
            here = line[4:]
            fields[here] = []
    for field in LABELS[:3]:
        text = "\n".join(fields.get(field, []))
        if field not in fields:
            problems.append(f'task #{number} needs the heading "### {field}"; open tasks with the task form')
        elif not has_words(text) or text.strip() == "_No response_":
            problems.append(f'task #{number} says nothing under "{field}"')
    required = required_checks(base)
    for line in filter(None, fields.get("Done when", [])):
        if problem := result_problem(line, required):
            problems.append(f'the line "{line}" in task #{number} {problem}')
    return problems


def tagged(number, boss):
    """The owner's open issues whose title says [PR NUMBER]."""
    found, page = [], 1
    while True:
        more = api(f"issues?state=open&creator={boss}&per_page=100&page={page}")
        found += [str(i["number"]) for i in more if "pull_request" not in i and f"[PR {number}]" in i["title"]]
        if len(more) < 100:
            return found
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
    if len(tasks) > 1 or tasks and not re.fullmatch(r"#[1-9][0-9]*", tasks[0]):
        return [f'the description may have only one line like "Task: #12", naming one issue; found {tasks}']
    titled = tagged(os.environ["PR"], boss)
    if len(titled) > 1:
        return [f"more than one open task says [PR {os.environ['PR']}] in its title: {', '.join('#' + n for n in titled)}"]
    if tasks and titled and tasks[0] != "#" + titled[0]:
        return [f"the description names task {tasks[0]}, but the title of task #{titled[0]} names this pull request"]
    if not tasks and not titled:
        return [f"no task: {boss} opens an issue with [PR {os.environ['PR']}] in its title, or the description names one "
                'in a line like "Task: #12"']
    number = titled[0] if titled else tasks[0][1:]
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
    problems += description_problems(number, boss, base)
    named = re.search(rf"\[ADR ({SLUG})\]$", issue["title"].strip())
    written = written_adrs(base)
    if len(written) > 1:
        problems.append(f"one task covers one ADR, and this writes {len(written)}: {', '.join(written)}")
    for path in written:
        if not named or not re.fullmatch(rf"docs/adr/\d{{4}}-{named.group(1)}\.md", path):
            problems.append(f"task #{number} doesn't cover {path}; its title must end with [ADR short-title], matching the file name")
    return problems


def plain(text):
    """Text for the log. GitHub acts on some codes in a log, and issue text must not reach it as one."""
    return "".join(c if c.isprintable() else ascii(c)[1:-1] for c in text).replace("##[", "## [")


if __name__ == "__main__":
    try:
        found = check(sys.argv[1])
    except Exception as e:  # fail closed
        found = [f"check error: {e!r}"]
    print("\n".join("FAIL: " + plain(x) for x in found) or "PASS")
    sys.exit(1 if found else 0)
