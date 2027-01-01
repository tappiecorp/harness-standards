#!/usr/bin/env python3
"""Put one idea's source in a folder, from ideas/NAME/idea.json. Run it in the repo root.

Usage: python3 -I fetch_source.py NAME OUT_DIR [CLAIM_FILE]   (prints the idea's own ledger ID, if it has one)
idea.json holds either "repo" (a public GitHub URL) and "commit" (40 characters),
or "local" (a folder in this repo). Notes in ideas/NAME/notes.md are added when present.
For a name like adr-0007, the source is that ADR, and idea.json holds only the claim.
With CLAIM_FILE, which a review needs, it also writes the idea's claim there, and stops if there is none.
"""
import json, os, pathlib, re, shutil, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import claim  # noqa: E402


def fetch(name, out, claim_file=None):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        sys.exit("the idea name must be lowercase words joined by hyphens")
    folder, out = pathlib.Path("ideas") / name, pathlib.Path(out)
    if not (folder / "idea.json").is_file():
        sys.exit(f"{folder}/idea.json does not exist")
    idea = json.loads((folder / "idea.json").read_text(encoding="utf-8"))
    if set(idea) - {"repo", "commit", "local", "ledger_id", "claim"}:
        sys.exit("idea.json has an unknown field")
    if ("repo" in idea) != ("commit" in idea) or ("repo" in idea and "local" in idea):
        sys.exit("idea.json needs repo with commit, or local")
    if not re.fullmatch(r"(L-\d{4})?", idea.get("ledger_id", "")):
        sys.exit("ledger_id must look like L-0001")
    if claim_file and claim.needed(name):
        wrong = claim.problems(idea)
        if wrong:
            sys.exit("; ".join(wrong))
        pathlib.Path(claim_file).write_text(claim.as_text(idea), encoding="utf-8")
    out.mkdir(parents=True)
    if re.fullmatch(r"adr-\d{4}", name):
        found = sorted(pathlib.Path("docs/adr").glob(f"{name[4:]}-*.md"))
        if len(found) != 1 or found[0].is_symlink():
            sys.exit(f"expected exactly one ADR numbered {name[4:]}")
        if set(idea) != {"claim"} or (folder / "notes.md").exists():
            sys.exit("the review of an ADR takes only a claim; its source is the ADR")
        shutil.copy(found[0], out / found[0].name)
    if "repo" in idea:
        if not re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+", idea["repo"]):
            sys.exit("repo must be a public https://github.com address")
        if not re.fullmatch(r"[0-9a-f]{40}", idea["commit"]):
            sys.exit("commit must be a full commit ID, not a branch or tag")
        env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_LFS_SKIP_SMUDGE": "1"}
        git = lambda *x: subprocess.run(["git", "-C", str(out), *x], check=True, capture_output=True, text=True, env=env).stdout
        git("init", "-q")
        git("fetch", "-q", "--depth", "1", idea["repo"], idea["commit"])
        git("-c", "core.symlinks=false", "checkout", "-q", "FETCH_HEAD")
        if git("rev-parse", "HEAD").strip() != idea["commit"]:
            sys.exit("the fetched commit is not the pinned one")
        shutil.rmtree(out / ".git")
    if "local" in idea:
        src, root = pathlib.Path(idea["local"]).resolve(), pathlib.Path.cwd().resolve()
        if root not in src.parents or not src.is_dir():
            sys.exit("local must be a folder in this repo")
        shutil.copytree(src, out, dirs_exist_ok=True, symlinks=True)
    if (folder / "notes.md").is_file():
        shutil.copy(folder / "notes.md", out / "owner-notes.md")
    if not any(p.is_file() for p in out.rglob("*")):
        sys.exit("the idea has no source")
    return idea.get("ledger_id", "")


if __name__ == "__main__":
    print(fetch(*sys.argv[1:]))
