#!/usr/bin/env python3
"""Release a run's files only if none holds a sign-in token or a term from PRIVATE_TERMS. Usage: python3 -I publish.py RUNS OUT_FILE"""
import pathlib, re, sys, tarfile

runs, out = pathlib.Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import private_terms  # noqa: E402

private = private_terms.pattern()
if not private:
    sys.exit("WITHHELD: PRIVATE_TERMS is not set, so nothing is published.")
files = [p for p in sorted(runs.rglob("*")) if p.is_file()]
if any(private_terms.found(private, p.read_text(encoding="utf-8", errors="replace")) for p in files):
    sys.exit("WITHHELD: the results contain a term on the private list, so nothing is published.")
if any(re.search(rb"sk-ant-|CLAUDE_CODE_OAUTH_TOKEN=", p.read_bytes()) for p in files):
    sys.exit("WITHHELD: the results may contain a sign-in token, so nothing is published. Replace the token.")
with tarfile.open(out, "w:gz") as tar:
    tar.add(runs, arcname="runs")
print((runs / "output.txt").read_text(encoding="utf-8"), end="")
