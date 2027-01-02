#!/usr/bin/env python3
"""A pull request has one task, and may write only the ADR which that task names.

python3 -I one_task.py refs/remotes/origin/main    with PR, GITHUB_REPOSITORY and GH_TOKEN set, inside a clone whose HEAD is the pull request

The task is an open issue, opened by the code owner. Either its title says [PR 51], with this pull request's number, or
the description has exactly one line that says "Task: #12". If both are there, they must name the same issue.
If the pull request adds an ADR or changes an ADR's text, the issue's title must end with [ADR short-title].
The issue's description needs the task form's fields: What is wanted, Why and Done when. Every Done when line ends with
"review" (the owner looks) or "check: NAME", where NAME is a check that the main branch requires, so GitHub blocks the
merge until it passes. Two more fields show which tasks overlap. Idea holds a ledger number like L-0007, or "none".
Files it will change holds one path per line, or a folder that ends in "/". The pull request may change only those files
and CHANGELOG.md. If an older open task of the owner's has the same idea or shares a file, the newer one can't merge
until the older one is closed. Sharing only CHANGELOG.md or docs/ledger.md is fine. The owner must be the last one who renamed the issue or edited its description.
Run it from the main branch, or a pull request could edit its own check. Exit 0: passes. Exit 1: fails.
"""
import json, os, re, subprocess, sys

SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
# As in .github/ISSUE_TEMPLATE/task.yml. Only the last may be empty.
LABELS = ("What is wanted", "Why", "Done when", "Idea", "Files it will change", "Out of scope")
REMOTE = "refs/remotes/origin/"  # the full name, because a tag called origin/main would win over the short one
IDEA = r"L-[0-9]{4}"
SHARED = "CHANGELOG.md"  # nearly every change adds a line here, so no task has to list it
COMMON = (SHARED, "docs/ledger.md")  # every idea adds an entry to the ledger, so these say nothing about overlap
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
    rules = api(f"rules/branches/{base.removeprefix(REMOTE)}?per_page=100")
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


def fields(body):
    """The lines under each heading of the form in a task's description, and every line that looks like a wrong heading."""
    found, wrong, here = {}, [], None
    for line in (x.strip() for x in (body or "").splitlines()):
        label = " ".join(re.findall(r"[^\W_]+", line)).lower()
        if label not in (x.lower() for x in LABELS):
            found.setdefault(here, []).append(line)
        elif line.removeprefix("### ") not in LABELS or not line.startswith("### ") or line[4:] in found:
            wrong.append(line)
        else:
            here = line[4:]
            found[here] = []
    return found, wrong


def ideas(title, body):
    """The idea numbers in a task's Idea field and title. Tasks from before that field have only a title."""
    return {n.upper() for text in (title, *fields(body)[0].get("Idea", [])) for n in re.findall(rf"\b{IDEA}\b", text, re.I)}


def files(body):
    """The paths in a task's file list, without list marks and code marks."""
    found = [re.sub(r"^`([^`]*)`$", r"\1", re.sub(r"^[-*][ \t]+", "", x)) for x in fields(body)[0].get("Files it will change", [])]
    return [x for x in found if x and x != "_No response_"]


def unreadable(body):
    """The lines in a task's file list that aren't a plain path. Anything that GitHub could hide isn't allowed."""
    return [x for x in files(body) if not re.fullmatch(r"[^\s*?<>`:\\/]+(/[^\s*?<>`:\\/]+)*/?", x) or {".", ".."} & set(x.split("/"))]


def covers(listed, path):
    return path == listed or listed.endswith("/") and path.startswith(listed)


def shared(mine, theirs):
    """The paths that two file lists have in common. A folder shares everything in it."""
    return sorted({b if covers(a, b) else a for a in mine for b in theirs
                   if (covers(a, b) or covers(b, a)) and not {a, b} & {*COMMON}})


def overlaps(title, body, tasks):
    """(issue, same ideas, shared files) for each of TASKS that has something in common with this title and description."""
    found = [(t, sorted(ideas(title, body) & ideas(t["title"], t["body"])), shared(files(body), files(t["body"]))) for t in tasks]
    return [x for x in found if x[1] or x[2]]


def text_problems(name, title, body, required):
    """What is wrong with the text of a task, which NAME describes."""
    problems = []
    if html := re.search(r"<(?!https?://)[a-z/!?]", body, re.I):  # the owner must see all that is read here
        problems.append(f'the description of {name} holds "{html[0]}", the start of HTML, which can hide text')
    found, wrong = fields(body)
    problems += [f'{name} has the line "{line}"; each field needs one heading, exactly as in the task form' for line in wrong]
    for field in LABELS[:-1]:
        text = "\n".join(found.get(field, []))
        if field not in found:
            problems.append(f'{name} needs the heading "### {field}"; open tasks with the task form')
        elif not has_words(text) or text.strip() == "_No response_":
            problems.append(f'{name} says nothing under "{field}"')
    for line in filter(None, found.get("Done when", [])):
        if problem := result_problem(line, required):
            problems.append(f'the line "{line}" in {name} {problem}')
    idea = "\n".join(filter(None, found.get("Idea", [])))
    if idea not in ("", "_No response_"):
        if not re.fullmatch(rf"{IDEA}|none", idea, re.I):
            problems.append(f'{name} must have one ledger number like L-0007, or "none", under "Idea"')
        elif ideas(title, "") - {idea.upper()}:
            problems.append(f'the title of {name} names {", ".join(sorted(ideas(title, "")))}, but its Idea field says {idea}')
    for path in unreadable(body):
        problems.append(f'"{path}" isn\'t a file or a folder ending in "/", written from the top of the repository')
    return problems


def description_problems(number, title, boss, base):
    """What is wrong with the task's description, and the description. Only GraphQL says who edited it."""
    name = os.environ["GITHUB_REPOSITORY"].split("/")
    issue = gh("graphql", "-f", f"query={DESCRIPTION}", "-f", f"owner={name[0]}", "-f", f"name={name[1]}",
               "-F", f"number={number}")["data"]["repository"]["issue"]
    problems = []
    if issue["lastEditedAt"] and (issue["editor"] or {}).get("login") != boss:
        problems.append(f"the description of task #{number} was last edited by someone other than {boss}")
    return problems + text_problems(f"task #{number}", title, issue["body"], required_checks(base)), issue["body"]


def open_tasks(boss):
    """The owner's open issues."""
    found, page = [], 1
    while True:
        more = api(f"issues?state=open&creator={boss}&per_page=100&page={page}")
        found += [i for i in more if "pull_request" not in i]
        if len(more) < 100:
            return found
        page += 1


def adr_text(commit, path):
    """An ADR without its status line, or None if it isn't there."""
    if not git("ls-tree", "--name-only", commit, "--", path).strip():
        return None
    return [x for x in git("show", f"{commit}:{path}").split("\n") if not x.startswith("- **Status:**")]


def changed(base, *where):
    """Every path that this pull request adds, changes or deletes. A rename counts as both."""
    start = git("merge-base", "--all", base, "HEAD").split()
    if len(start) != 1:
        raise ValueError("main and this pull request need exactly one newest commit in common")
    return git("diff", "--no-renames", "--ignore-submodules=none", "--name-only", "-z", *start, "HEAD", "--", *where).split("\0")[:-1]


def written_adrs(base):
    """Every ADR this pull request adds or rewrites. A change to only the status line, or a deletion, doesn't count."""
    start = git("merge-base", base, "HEAD").strip()
    return [p for p in changed(base, "docs/adr") if adr_text("HEAD", p) not in (None, adr_text(start, p))]


def check(base):
    boss = owner(base)
    body = re.sub(r"<!--.*?(-->|\Z)", "", api(f"pulls/{os.environ['PR']}")["body"] or "", flags=re.S)
    tasks = re.findall(r"^[ \t]*Task:[ \t]*(.*?)[ \t\r]*$", body, re.M | re.I)
    if len(tasks) > 1 or tasks and not re.fullmatch(r"#[1-9][0-9]*", tasks[0]):
        return [f'the description may have only one line like "Task: #12", naming one issue; found {tasks}']
    everything = open_tasks(boss)
    titled = [str(i["number"]) for i in everything if f"[PR {os.environ['PR']}]" in i["title"]]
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
    wrong, text = description_problems(number, issue["title"], boss, base)
    problems += wrong
    for task, same, both in overlaps(issue["title"], text, [i for i in everything if i["number"] < int(number)]):
        if same:
            problems.append(f"task #{number} is a duplicate: older open task #{task['number']} is for {', '.join(same)} too; use that one")
        else:
            problems.append(f"older open task #{task['number']} also changes {', '.join(both)}; this waits until it is closed")
    extra = [p for p in changed(base) if p != SHARED and not any(covers(x, p) for x in files(text))]
    if extra:
        problems.append(f"task #{number} doesn't list these files, which this changes: {', '.join(extra)}")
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
        # A repeated run keeps the workflow file it started with, and older ones pass the short name.
        found = check(REMOTE + sys.argv[1].removeprefix(REMOTE).removeprefix("origin/"))
    except Exception as e:  # fail closed
        found = [f"check error: {e!r}"]
    print("\n".join("FAIL: " + plain(x) for x in found) or "PASS")
    sys.exit(1 if found else 0)
