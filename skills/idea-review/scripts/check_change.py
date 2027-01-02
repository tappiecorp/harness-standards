#!/usr/bin/env python3
"""Check a branch against the idea-review rules. Run it in CI on every pull request.

python3 -I check_change.py ledger BASE             one new entry or edits, nothing else, and no unreviewed adoption
python3 -I check_change.py copied BASE SOURCE_DIR  no text or code copied from the source
python3 -I check_change.py adrs BASE               no ADR accepted without a passed review of its exact text, and accepted ADRs locked
python3 -I check_change.py settings BASE           no change to config.json without a newer accepted ADR that lists exactly that change
python3 -I check_change.py pr BASE SOURCES_DIR     all of them, as they apply to a pull request, and a claim for each new idea
ledger and adrs also need gh with GITHUB_REPOSITORY, and ledger needs PRIVATE_TERMS (comma-separated, from a CI secret) and blocks any of them.
BASE is a full name, such as refs/remotes/origin/main. Run it inside the repo. Exit 0: passes. Exit 1: fails.
"""
import json, os, pathlib, re, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import claim, private_terms  # noqa: E402

CONFIG = "skills/idea-review/config.json"
CFG = json.loads((pathlib.Path(__file__).resolve().parent.parent / "config.json").read_text())


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def added(base, *paths):
    diff = git("diff", "--no-ext-diff", "--no-renames", "--unified=0", f"{base}...HEAD", "--", *paths)
    return [x[1:] for x in diff.splitlines() if x.startswith("+") and not x.startswith("+++ ")]


def api(path):
    return json.loads(subprocess.run(["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/{path}"],
                                     capture_output=True, text=True, check=True).stdout)


def all_runs():
    """Every review run started by hand on main, from GitHub's own list, newest first."""
    runs, page = [], 1
    while True:
        more = api(f"workflows/idea-review.yml/runs?branch=main&event=workflow_dispatch&per_page=100&page={page}")["workflow_runs"]
        runs += more
        if len(more) < 100:
            return sorted(runs, key=lambda r: r["run_number"], reverse=True)
        page += 1


def passed_review(name, base, runs):
    """The commit of NAME's latest review, if it passed. A run that stopped before any reviewer started is ignored."""
    # A tag can be called main too, so the run's commit must be one that main itself has pointed to.
    history = set(git("rev-list", "--first-parent", base).split())
    for r in runs:
        if r["display_title"] != f"Idea review: {name}" or r["event"] != "workflow_dispatch" or r["head_branch"] != "main" or r["head_sha"] not in history:
            continue
        if r["conclusion"] == "success":
            return r["head_sha"] if r["run_attempt"] == 1 else None
        seen = [j["conclusion"] for j in api(f"runs/{r['id']}/jobs?filter=all&per_page=100")["jobs"] if j["name"] == "Three reviews"]
        if not seen or any(c != "skipped" for c in seen):  # it was blocked, is still running, or GitHub doesn't say
            return None
    return None


def adr_accepted(base, number):
    files = git("ls-tree", "-r", "--name-only", base, "--", "docs/adr").split()
    match = [f for f in files if f.startswith(f"docs/adr/{number}-")]
    return len(match) == 1 and bool(re.search(r"^- \*\*Status:\*\* accepted\s*$", git("show", f"{base}:{match[0]}"), re.M))


def adr(commit, path):
    """An ADR's status, and its text without the status line. (None, None) if the file isn't there."""
    if not git("ls-tree", "--name-only", commit, "--", path).strip():
        return None, None
    lines = git("show", f"{commit}:{path}").split("\n")
    status = [x for x in lines if "**Status:**" in x]
    m = re.fullmatch(r"- \*\*Status:\*\* (proposed|accepted|rejected|deprecated|superseded by ADR-\d{4})", status[0]) if len(status) == 1 else None
    return m.group(1) if m else "invalid", [x for x in lines if x not in status]


def adrs(base):
    """An ADR is accepted only after a passed review of its exact text. After that, only its status may change."""
    problems, runs = [], None
    for path in git("diff", "--no-renames", "--name-only", f"{base}...HEAD", "--", "docs/adr").split("\n")[:-1]:
        m = re.fullmatch(r"docs/adr/(\d{4})-[a-z0-9]+(?:-[a-z0-9]+)*\.md", path)
        if not m:
            problems.append(f"{path} is not named docs/adr/NNNN-short-title.md")
            continue
        (before, old), (after, new) = adr(base, path), adr("HEAD", path)
        if before not in (None, "proposed", "rejected"):  # it has been accepted, so it is locked
            if after is None:
                problems.append(f"{path}: an accepted ADR can't be deleted")
            elif new != old:
                problems.append(f"{path}: only the status line of an accepted ADR may change")
            elif after != before and not after.startswith(("superseded", "deprecated")):
                problems.append(f"{path}: an ADR that was {before} can't become {after}")
            elif after != before and after.startswith("superseded") and not adr_accepted("HEAD", after[-4:]):
                problems.append(f"{path}: ADR-{after[-4:]}, which replaces it, is not accepted")
            continue
        if before == "rejected" and after != "rejected":  # deleting it would let a later pull request add it back
            problems.append(f"{path}: a rejected ADR stays rejected and can't be deleted; the decision needs a new ADR")
        if after is None:
            continue
        if len(git("ls-tree", "--name-only", "HEAD", "--", "docs/adr/").split(f"docs/adr/{m.group(1)}-")) != 2:
            problems.append(f"{path}: number {m.group(1)} is used more than once")
        if after not in ("proposed", "rejected", "accepted"):
            problems.append(f"{path}: the status of a new ADR must be one line that says proposed, rejected or accepted")
        if after == "accepted":
            runs = all_runs() if runs is None else runs
            commit = passed_review(f"adr-{m.group(1)}", base, runs)
            if not commit:
                problems.append(f"{path} is accepted, but GitHub shows no passing review named adr-{m.group(1)}, or a later one didn't pass")
            elif adr(commit, path)[1] != new:
                problems.append(f"{path} is accepted, but its text is not the text that was reviewed")
    return problems


def flat(value, name=""):
    """Each setting under its full name, such as runner.max_rounds. A list counts as one setting."""
    if not isinstance(value, dict) or not value:
        return {name: value}
    if any("." in key for key in value):
        raise ValueError("a setting's name may not contain a dot, because it could hide another setting")
    return {k: v for key, item in value.items() for k, v in flat(item, f"{name}.{key}" if name else key).items()}


def settings(base):
    """A review setting changes only if limits_adr names a newer ADR, accepted on BASE, that lists exactly this change."""
    old = json.loads(git("show", f"{git('merge-base', base, 'HEAD').strip()}:{CONFIG}"))
    new = json.loads(git("show", f"HEAD:{CONFIG}"))
    was, now = old.pop("limits_adr"), new.pop("limits_adr")
    before, after = flat(old), flat(new)
    same = lambda a, b: json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)  # 1 is not true here
    change = {k: after.get(k) for k in sorted({*before, *after}) if (k in before) != (k in after) or not same(before.get(k), after.get(k))}
    if not change and now == was:
        return []
    if not re.fullmatch(r"ADR-\d{4}", now) or now <= was:
        return [f"{CONFIG}: a setting changed, so limits_adr must name an ADR newer than {was}. The change: {json.dumps(change)}"]
    if not adr_accepted(base, now[4:]):
        return [f"{CONFIG}: {now} is not an accepted ADR on {base}"]
    text = git("grep", "-h", "", base, "--", f"docs/adr/{now[4:]}-*")
    listed = re.findall(r"^```json review-settings\n(.*?)^```$", text, re.M | re.S)
    if len(listed) != 1 or not same(json.loads(listed[0]), change):
        return [f"{CONFIG}: {now} must list exactly this change in one review-settings block: {json.dumps(change)}"]
    return []


def entries(text):
    parts = re.split(r"^(?=### )", text, flags=re.M)
    found = {}
    for part in parts[1:]:
        m = re.match(r"### L-(\d{4})\. \S", part)
        if not m or m.group(1) in found:
            raise ValueError("every ledger heading must be a unique L-NNNN entry")
        found[m.group(1)] = part.strip()
    return parts[0], found


def ledger(base):
    """A ledger pull request adds one entry, or edits old ones, and touches nothing else."""
    path, problems = CFG["ledger"]["path"], []
    changed = git("diff", "--no-renames", "--name-only", f"{base}...HEAD").split("\n")[:-1]
    if changed != [path]:
        problems.append(f"only {path} may change; this branch changes {changed}")
    _, old = entries(git("show", f"{git('merge-base', base, 'HEAD').strip()}:{path}"))
    _, new = entries(git("show", f"HEAD:{path}"))
    fresh = [n for n in new if n not in old]
    edited = [n for n in new if n in old and new[n] != old[n]]
    following = f"{max(map(int, old), default=0) + 1:04d}"
    if fresh and (fresh != [following] or list(new)[-1] != following):
        problems.append(f"expected exactly one new entry, L-{following}, at the end")
    if fresh and (edited or set(old) - set(new)):
        problems.append("a pull request that adds an entry may not change old ones")
    runs = None
    for n in fresh + edited:
        lines = {}
        for name, value in re.findall(r"^\s*[-*]\s*\*\*([^*:]+):?\*\*:?[ \t]*(.*)$", new[n], re.M):
            lines.setdefault(name.strip(), []).append(value.strip())
        for field in CFG["ledger"]["fields"]:
            if len(lines.get(field, [])) != 1 or not lines[field][0]:
                problems.append(f"L-{n} needs exactly one {field} line")
        verdict = (lines.get("Verdict") or [""])[0].lower()
        if not verdict.startswith(("adopt idea", "investigate", "reject")):
            problems.append(f"L-{n}: the verdict must start with adopt idea, investigate or reject")
        if "adopt" in verdict:
            review = lines.get("Review", [])
            if len(review) != 1:
                problems.append(f"L-{n} says adopt, so it needs one Review line: the idea's name, or an accepted ADR")
            elif re.fullmatch(r"ADR-\d{4}", review[0]):
                if not adr_accepted(base, review[0][4:]):
                    problems.append(f"L-{n}: {review[0]} is not an accepted ADR on {base}")
            else:
                runs = all_runs() if runs is None else runs
                if review[0].startswith("test-") or not passed_review(review[0], base, runs):
                    problems.append(f"L-{n} says adopt, but GitHub shows no passing review named {review[0]}, or a later one didn't pass")
    text = "\n".join(added(base, path))
    private = private_terms.pattern()
    if not private:
        problems.append("PRIVATE_TERMS is not set, so private details can't be checked")
    if private and private.search(text):
        problems.append("the entry contains a term on the private list")
    if re.search(r"[\w.+-]+@[\w-]+\.\w|\b(10|127|192\.168|172\.(1[6-9]|2\d|3[01]))(\.\d{1,3}){2,3}\b", text):
        problems.append("the entry contains an email or private network address")
    return problems


def words(text):
    return re.findall(r"\w+", text.lower())


def copied(base, source):
    n, seen = CFG["copy_window_words"], {}
    files = [p for p in sorted(pathlib.Path(source).rglob("*"))
             if p.is_file() and ".git" not in p.relative_to(source).parts]
    if not files:
        return ["the source folder is empty or missing"]
    for p in files:
        w = words(p.read_text(encoding="utf-8", errors="replace"))
        for i in range(max(1, len(w) - n + 1)):
            if w:
                seen.setdefault(tuple(w[i:i + n]), p.name)
    ours, problems = words("\n".join(added(base))), []
    sizes = {len(k) for k in seen}
    for size in sizes:
        for i in range(len(ours) - size + 1):
            hit = seen.get(tuple(ours[i:i + size]))
            if hit and size >= min(n, 8):
                problems.append(f"copied from {hit}: \"{' '.join(ours[i:i + size])}\"")
                return problems
    return problems


def pr(base, sources):
    """SOURCES_DIR holds one folder per idea. Without any, there is nothing to compare with."""
    changed = git("diff", "--no-renames", "--name-only", f"{base}...HEAD").split("\n")[:-1]
    problems = (ledger(base) if CFG["ledger"]["path"] in changed else []) + adrs(base) + (settings(base) if CONFIG in changed else [])
    for path in changed:
        m = re.fullmatch(r"ideas/([^/]+)/idea\.json", path)
        if m and claim.needed(m.group(1)) and git("ls-tree", "--name-only", "HEAD", "--", path).strip():
            try:
                wrong = claim.problems(json.loads(git("show", f"HEAD:{path}")))
            except ValueError:
                wrong = ["it is not valid JSON"]
            problems += [f"{path}: {x}" for x in wrong]
    root = pathlib.Path(sources)
    if not root.is_dir():
        return problems + ["the folder of idea sources is missing"]
    for folder in sorted(root.iterdir()):
        problems += [f"{folder.name}: {x}" for x in copied(base, folder)]
    return problems


if __name__ == "__main__":
    try:
        kind, args = sys.argv[1], sys.argv[2:]
        if not args[0].startswith("refs/"):
            raise ValueError("BASE must be a full name that starts with refs/")
        found = {"ledger": ledger, "copied": copied, "adrs": adrs, "settings": settings, "pr": pr}[kind](*args)
    except Exception as e:  # fail closed
        found = [f"check error: {e!r}"]
    print("\n".join("FAIL: " + x for x in found) or "PASS")
    sys.exit(1 if found else 0)
