#!/usr/bin/env python3
"""Look for open tasks that overlap a drafted one, then print the link that fills in the task form.

python3 -I task_link.py DRAFT.json    with GITHUB_REPOSITORY set, inside a clone with an up-to-date origin/main

The draft holds title, wanted, why, done, idea, files and, if there is one, out-of-scope. All are text, and files has one
path per line. It is held to the same rules as in one_task.py, which checks the finished task again on every pull request.
Exit 0: a link, with any open task that shares a file. Exit 1: no link, because the draft breaks a rule or another open
task has the same idea.
"""
import json, os, pathlib, sys
from urllib.parse import quote, urlencode

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # -I leaves it out
import one_task

LABELS = {"wanted": "What is wanted", "why": "Why", "done": "Done when", "idea": "Idea", "files": "Files it will change",
          "out-of-scope": "Out of scope"}  # the ids and labels in .github/ISSUE_TEMPLATE/task.yml


def main(draft, base=one_task.REMOTE + "main"):
    wrong = [k for k in draft if k != "title" and k not in LABELS] + [k for k, v in draft.items() if not isinstance(v, str)]
    if wrong or not draft.get("title", "").strip():
        return 1, [f"FAIL: the draft needs a title, and only text under title, {', '.join(LABELS)}; wrong: {wrong or 'title'}"]
    title = draft["title"].strip()
    body = "\n\n".join(f"### {label}\n\n{draft.get(key, '').strip() or '_No response_'}" for key, label in LABELS.items())
    problems = one_task.text_problems("the draft", title, body, one_task.required_checks(base))
    if problems:
        return 1, ["FAIL: " + x for x in problems]
    tasks = one_task.open_tasks(one_task.owner(base))
    found = one_task.overlaps(title, body, tasks)
    if any(same for _, same, _ in found):
        return 1, [f"NO LINK: use open task #{t['number']} ({t['title']}), which is for {', '.join(same)} too" for t, same, _ in found if same]
    say = [f"OVERLAP: open task #{t['number']} ({t['title']}) also changes {', '.join(both)}. "
           "The new task's pull request waits until that one is closed." for t, _, both in found]
    say = say or [f"No overlap found with the {len(tasks)} open tasks."]
    bare = [f"#{t['number']}" for t in tasks if not one_task.files(t["body"])]
    if bare:
        say.append(f"These open tasks list no files, so only an idea number could match: {', '.join(bare)}.")
    odd = [f"#{t['number']}" for t in tasks if one_task.unreadable(t["body"]) or one_task.fields(t["body"])[1]]
    if odd:
        say.append(f"These open tasks have a repeated heading or file lines that aren't plain paths, so a shared file could be missed: {', '.join(odd)}.")
    fields = {"template": "task.yml", "title": title, **{k: draft[k].strip() for k in LABELS if draft.get(k, "").strip()}}
    return 0, [*say, f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/issues/new?{urlencode(fields, quote_via=quote)}"]


if __name__ == "__main__":
    try:
        code, lines = main(json.loads(pathlib.Path(sys.argv[1]).read_text()))
    except Exception as e:  # no link without a finished search
        code, lines = 1, [f"FAIL: {e!r}"]
    print("\n".join(one_task.plain(x) for x in lines))
    sys.exit(code)
