#!/usr/bin/env python3
"""Build one reviewer's folder, with a receipt code at the end of each file it must read.

Usage: python3 -I pack.py --run RUN --idea NAME --review REVIEW --source DIR --repo DIR
Run it for viability first. Security and challenge get the draft from RUN/results/viability.json.
The folder is RUN/packets/REVIEW. The keys go to RUN/keys, which reviewers must not open.
"""
import argparse, hashlib, json, pathlib, re, secrets, shutil, sys

SKILL = pathlib.Path(__file__).resolve().parent.parent


def neutral(rel, suffix):
    """Rename so that no tool loads a reviewed file as its own instructions or settings."""
    parts = ["_" + p if p.startswith(".") else p for p in rel.split("/")]
    name = parts[-1].lower()
    if suffix or name.startswith(("claude", "agents", "gemini")):
        parts[-1] += ".txt"
    return "/".join(parts)


def files_under(root):
    return sorted(p for p in root.rglob("*")
                  if (p.is_file() or p.is_symlink()) and ".git" not in p.relative_to(root).parts)


def main(argv=None):
    a = argparse.ArgumentParser()
    for name in ("run", "idea", "review", "source", "repo"):
        a.add_argument("--" + name, required=True)
    a.add_argument("--own-entry", default="", help="ledger ID of this idea, left out so it is not compared with itself")
    a.add_argument("--claim", default="", help="file with our claim about the idea")
    a = a.parse_args(argv)
    if a.own_entry and not re.fullmatch(r"L-\d{4}", a.own_entry):
        sys.exit("--own-entry must look like L-0001")
    cfg = json.loads((SKILL / "config.json").read_text())
    required = cfg["required_reading"][a.review]
    run, source, repo = pathlib.Path(a.run), pathlib.Path(a.source), pathlib.Path(a.repo)
    packet, key_file = run / "packets" / a.review, run / "keys" / f"{a.review}.json"
    if packet.exists() or key_file.exists():
        sys.exit(f"{packet} already exists; use a new run folder")

    receipts, unreadable = {}, []

    def put(src, rel, with_receipt, drop=""):
        dest = packet / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        try:
            if src.is_symlink() or src.stat().st_size > cfg["max_file_bytes"]:
                raise ValueError
            text = src.read_bytes().decode("utf-8")
        except ValueError:  # link, too large, or not text
            if with_receipt:
                unreadable.append(rel)
            return
        if drop:
            text, n = re.subn(rf"^### {drop}\..*?(?=^### |\Z)", "", text, flags=re.S | re.M)
            if n != 1:
                sys.exit(f"{drop} is not in {rel} exactly once")
        if with_receipt:
            receipts[rel] = secrets.token_hex(4)
            text = text.rstrip("\n") + f"\n[receipt {receipts[rel]}]\n"
        dest.write_text(text, encoding="utf-8")

    sources = files_under(source)
    if not sources:
        sys.exit("the source folder is empty")
    for p in sources:
        put(p, "source/" + neutral(p.relative_to(source).as_posix(), True), True)
    if a.claim:
        put(pathlib.Path(a.claim), "claim.md", True)
    # An ADR can be about the review itself, so its reviewers may read that code. Other ideas' reviewers may not.
    hidden = tuple(cfg["never_shown_in_adr_reviews" if re.fullmatch(r"adr-\d{4}", a.idea) else "never_shown_to_reviewers"])
    for p in files_under(repo):
        rel = p.relative_to(repo).as_posix()
        if rel.startswith(hidden) and not (a.idea.startswith("adr-") and rel == f"ideas/{a.idea}/idea.json"):
            continue
        put(p, "repo/" + neutral(rel, False), rel in required, a.own_entry if rel == cfg["ledger"]["path"] else "")
    missing = [r for r in required if "repo/" + r not in receipts]
    if missing:
        sys.exit("required reading is missing or unreadable: " + ", ".join(missing))
    if a.review != "viability":
        draft = json.loads((run / "results" / "viability.json").read_text())["draft_entry"]
        (packet / "draft.md").write_text(draft, encoding="utf-8")
    for name in ("rules.md", "result.schema.json"):
        shutil.copy(SKILL / name, packet / name)
    (packet / "reading-list.txt").write_text(
        f"Idea: {a.idea}\nRequired, read to the end:\n" + "".join(f"- {r}\n" for r in receipts))
    hashes = {p.relative_to(packet).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in packet.rglob("*") if p.is_file()}
    key_file.parent.mkdir(parents=True, exist_ok=True)
    (run / "results").mkdir(exist_ok=True)
    key_file.write_text(json.dumps(
        {"idea": a.idea, "receipts": receipts, "unreadable": unreadable, "hashes": hashes}, indent=1))
    return packet


if __name__ == "__main__":
    print(main())
