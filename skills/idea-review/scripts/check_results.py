#!/usr/bin/env python3
"""Decide whether an idea may go to the owner as "adopt idea". Any gap is a block.

Usage: python3 -I check_results.py RUN
Reads RUN/packets, RUN/keys, RUN/results/REVIEW.json and RUN/logs/REVIEW.jsonl.
run_review.py writes the logs. A result with no log, or a log that shows any
action outside the rules, is a block.
Exit 0: it may. Exit 1: it may not.
"""
import hashlib, json, os, pathlib, sys

SKILL = pathlib.Path(__file__).resolve().parent.parent


NOT_USED = "Source code not used; write our own version."


def squash(text):
    return " ".join(text.split())


def audit(run, review, runner):
    """Read the tool log of one review. Return (session, files opened, problems)."""
    log = run / "logs" / f"{review}.jsonl"
    if not log.is_file():
        return None, set(), ["no tool log, so nothing shows what the reviewer did"]
    root = str((run / "packets" / review).resolve())
    inits, session, opened, problems, final = 0, None, set(), [], None
    for line in log.read_text(encoding="utf-8").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            problems.append("unreadable line in the tool log")
            continue
        if e.get("type") == "system" and e.get("subtype") == "init":
            inits += 1
            session = e.get("session_id")
            if sorted(e.get("tools", ["?"])) != sorted(runner["tools"]):
                problems.append(f"reviewer had other tools: {e.get('tools')}")
            if e.get("mcp_servers", ["?"]):
                problems.append("reviewer had connected servers")
            if e.get("model") != runner["model"]:
                problems.append(f"reviewer ran on {e.get('model')}, not {runner['model']}")
            if os.path.realpath(e.get("cwd", "/")) != root:
                problems.append("reviewer did not start in its own folder")
        elif e.get("type") == "assistant":
            for part in e["message"]["content"]:
                if part.get("type") != "tool_use":
                    continue
                name, arg = part.get("name"), part.get("input", {})
                if name not in runner["tools"]:
                    problems.append(f"used {name}")
                    continue
                path = arg.get("file_path") or arg.get("path") or root
                real_path = os.path.realpath(os.path.join(root, path))
                pattern = str(arg.get("pattern", "")) if name == "Glob" else str(arg.get("glob", ""))
                if not (real_path == root or real_path.startswith(root + os.sep)) \
                        or pattern.startswith(("/", "~")) or ".." in pattern:
                    problems.append(f"tried to look outside its folder: {name} {path} {pattern}".rstrip())
                elif name == "Read":
                    opened.add(os.path.relpath(real_path, root))
        elif e.get("type") == "result":
            final = e
    if inits != 1:
        problems.append("the log does not show exactly one session start")
    if not final or final.get("subtype") != "success" or final.get("is_error"):
        cut = "budget" in str((final or {}).get("subtype"))
        problems.append("the review was cut off at its spending cap" if cut else "the review did not finish normally")
    else:
        saved = run / "results" / f"{review}.json"
        if not saved.is_file() or saved.read_text(encoding="utf-8") != final.get("result"):
            problems.append("the saved result is not what the reviewer returned")
    return session, opened, problems


def check(r, key, packet, questions, opened):
    """Return (blocks, notes) for one schema-valid result."""
    blocks, notes = [], []
    required = set(questions["required"])
    every = required | set(questions["optional"])

    now = {p.relative_to(packet).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
           for p in packet.rglob("*") if p.is_file()}
    if now != key["hashes"]:
        blocks.append("the reviewer's folder changed during the review")
    if r["idea"] != key["idea"]:
        blocks.append("result is for a different idea")

    read = {f for f, code in key["receipts"].items() if r["receipts"].get(f) == code and f in opened}
    unread = sorted(set(key["receipts"]) - read)
    if unread:
        blocks.append("not read to the end: " + ", ".join(unread))
    if key["unreadable"]:
        blocks.append("could not be given to the reviewer: " + ", ".join(key["unreadable"]))
    if r["not_available"]:
        blocks.append("not available: " + ", ".join(r["not_available"]))

    texts = {k: [squash(p.read_text(encoding="utf-8")) for p in (packet / k).rglob("*") if p.is_file()]
             for k in ("source", "repo")}
    draft = r.get("draft_entry") or ((packet / "draft.md").read_text(encoding="utf-8")
                                     if (packet / "draft.md").exists() else "")
    texts["draft"] = [squash(draft)]

    if r["source_code_unsafe"] and NOT_USED not in texts["draft"][0]:
        blocks.append("the source code is unsafe and the draft does not exclude it")

    def real(item):
        return any(squash(item["quote"]) in t for t in texts[item["quote_from"]])

    ids = [a["id"] for a in r["answers"]]
    if len(ids) != len(set(ids)) or set(ids) != every:
        blocks.append("questions missing, repeated or from another brief")
    kept = []
    for f in r["findings"]:
        if f["question"] not in every:
            blocks.append(f"finding cites {f['question']}, which is not in this brief")
        elif real(f):
            kept.append(f)
        else:
            notes.append(f"dropped a finding on {f['question']}: quote not found in {f['quote_from']}")
    for f in kept:
        if f["severity"] == "blocking":
            blocks.append(f"{f['question']}: {f['problem']}")
    for a in r["answers"]:
        q = a["id"]
        severities = {f["severity"] for f in kept if f["question"] == q}
        if a["answer"] == "no" and not severities:
            blocks.append(f"{q}: answered no without a finding that has a real quote; run the review again")
        elif q in required and a["answer"] == "no" and "blocking" not in severities:
            blocks.append(f"{q}: required question answered no but not marked blocking")
        elif q in required and a["answer"] == "unknown":
            blocks.append(f"{q}: required question not answered: {a['reason']}")
        elif q in required and a["answer"] == "yes":
            own_draft = r["review"] == "viability" and a.get("quote_from") == "draft"
            quoted = "quote" in a and not own_draft and real(a)
            searched = set(a.get("looked_in", [])) - {"claim.md"} and all(
                f in read or f == "draft.md" or (f in key["hashes"] and f.startswith("repo/")) for f in a["looked_in"])
            if not quoted and not searched:
                blocks.append(f"{q}: answered yes without a real quote or a valid list of files searched")
    if r["result"] == "block" and not blocks:
        blocks.append("reviewer said block without a supported reason; run the review again")
    if r["result"] == "pass" and blocks:
        notes.append("reviewer said pass, but the checks do not agree")
    if r["review"] == "viability" and r["recommendation"] != "adopt idea":
        blocks.append(f"recommendation is \"{r['recommendation']}\"")
    return blocks, notes


def one_line(text):
    """Reviewer text stays on one line, so it can't add lines of its own to the report."""
    return " ".join(text.split())


def main(run):
    import jsonschema
    run = pathlib.Path(run)
    config = json.loads((SKILL / "config.json").read_text())
    questions = config["questions"]
    validator = jsonschema.Draft202012Validator(json.loads((SKILL / "result.schema.json").read_text()))
    ok, ideas, unsafe, sessions = True, set(), [], []
    for review in questions:
        session, opened, problems = audit(run, review, config["runner"])
        sessions.append(session)
        try:
            r = json.loads((run / "results" / f"{review}.json").read_text(encoding="utf-8"))
            key = json.loads((run / "keys" / f"{review}.json").read_text(encoding="utf-8"))
            errors = [f"{e.json_path}: {e.message}" for e in validator.iter_errors(r)]
            if not errors and r["review"] != review:
                errors = [f"this is a {r['review']} result"]
        except (OSError, ValueError) as e:
            errors = [str(e)]
        if errors:
            ok = False
            print(f"BLOCK {review}: no valid result: {one_line(errors[0])}")
            for line in problems:
                print(f"  - {one_line(line)}")
            continue
        ideas.add(key["idea"])
        if r["source_code_unsafe"]:
            unsafe.append(review)
        blocks, notes = check(r, key, run / "packets" / review, questions[review], opened)
        blocks = problems + blocks
        ok = ok and not blocks
        print(f"{'BLOCK' if blocks else 'PASS'} {review}")
        for line in blocks:
            print(f"  - {one_line(line)}")
        for line in notes:
            print(f"  (note) {one_line(line)}")
    if not all(sessions) or len(set(sessions)) != len(sessions):
        ok = False
        print("BLOCK: the logs do not show a separate session for each review")
    if len(ideas) > 1:
        ok = False
        print("BLOCK: results are for different ideas")
    if unsafe:
        print("WARNING: unsafe source code reported by " + ", ".join(unsafe) + ". Do not use it; write our own version.")
    print("OUTCOME: may go to the owner as \"adopt idea\"" if ok else "OUTCOME: may not be adopted as it stands")
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1]))
    except Exception as e:  # fail closed
        print(f"BLOCK: checker error: {e}")
        sys.exit(1)
