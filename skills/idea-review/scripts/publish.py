#!/usr/bin/env python3
"""Release a run's files only if none holds a sign-in token or a term from PRIVATE_TERMS. Usage: python3 -I publish.py RUNS OUT_FILE"""
import json, pathlib, re, sys, tarfile

runs, out = pathlib.Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import private_terms  # noqa: E402

private = private_terms.pattern()
if not private:
    sys.exit("WITHHELD: PRIVATE_TERMS is not set, so nothing is published.")
files = [p for p in sorted(runs.rglob("*")) if p.is_file()]
if any(private_terms.found(private, p.read_text(encoding="utf-8", errors="replace")) for p in files):
    sys.exit("WITHHELD: the results contain a term on the private list, so nothing is published.")
# A prefix alone is not a token: an ADR's results hold this file, and reviewers write about it.
if any(re.search(rb"sk-ant-[\w-]{20}|CLAUDE_CODE_OAUTH_TOKEN=[\\\"']*[\w-]{20}", p.read_bytes()) for p in files):
    sys.exit("WITHHELD: the results may contain a sign-in token, so nothing is published. Replace the token.")
with tarfile.open(out, "w:gz") as tar:
    tar.add(runs, arcname="runs")


def inert(text):
    """Keep reviewer text from ending the code block, hiding characters or running a GitHub log command."""
    text = "".join(c if c.isprintable() else " " for c in text)
    return text.replace("`", "'").replace("::", ": :").replace("##[", "# #[")


def reasons(result):
    """One reviewer's answers and findings, one line each."""
    r = json.loads(result.read_text(encoding="utf-8"))
    for a in r["answers"]:
        proof = f'"{a["quote"]}" ({a["quote_from"]})' if "quote" in a else ", ".join(a.get("looked_in", [])) or "none"
        yield f"{a['id']} {a['answer']}: {a['reason']} [evidence: {proof}]"
    for f in r["findings"]:
        yield f"{f['severity']} finding on {f['question']}: {f['problem']} [evidence: \"{f['quote']}\" ({f['quote_from']})]"
        if f.get("suggested_change"):
            yield f"suggested change: {f['suggested_change']}"
    if "recommendation" in r:
        yield f"recommendation: {r['recommendation']}"


for line in (runs / "output.txt").read_text(encoding="utf-8").splitlines():
    print(inert(line))
print("\nWhat the reviewers wrote. This is model text; only the lines above are checked by code.")
for result in sorted(runs.glob("*/round-*/results/*.json")):
    print(f"\n{result.stem}")
    try:
        lines = list(reasons(result))
    except (ValueError, KeyError, TypeError, AttributeError):
        lines = ["no readable result; see the evidence file"]
    for line in lines:
        line = inert(" ".join(line.split()))
        print("  | " + (line if len(line) <= 700 else line[:700] + " [cut]"))
