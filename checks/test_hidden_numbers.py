#!/usr/bin/env python3
"""Plant limits that hidden_numbers.py must flag, and lines it must leave alone."""
import pathlib
import subprocess
import sys
import tempfile

SCRIPT = pathlib.Path(__file__).resolve().with_name("hidden_numbers.py")

BAD = """\
Stop after 3 failed attempts.
Stop after three failures.
Give up after 15 minutes.
Use a 30-second timeout.
Set the timeout to 900.
Spend no more than $2 per review.
Spend USD 5 at most.
Keep the file under 200 lines.
Read up to 20 files.
Run at most two review rounds.
Open at most one pull request.
Retry twice, then stop.
Retry it once.
Pass `--max-turns 8` to the command.
maxTurns: 8
max_rounds = 2
| Review rounds | limit | 2 |
Stop when coverage is below 80%.
Keep 10k tokens free.
Do no more than three
fix cycles.
- Allow at least two tests per change.
""".replace("three\nfix", "three\x01fix").splitlines()

GOOD = """\
Open one pull request per idea.
Settle three things with the owner.
It needs at least one test, and more than one is better.
See P13, ADR-0007 and L-0008 for the limit.
Steps 6 and 7 don't apply.
3. Check the limit in `config.json`.
Written 2026-12-29, for version 4 of the rules.
Stop when `max_rounds` in `config.json` is reached.
Stop at the limit. Three reviewers then report.
It has a review round left.
See [the limit](docs/0003-limits.md) in #12.
It exits with exit code 1 when a cap is reached.
""".splitlines()


def run(text, name="skills/demo/SKILL.md", args=()):
    with tempfile.TemporaryDirectory() as folder:
        for path in {name, "skills/demo/SKILL.md", "agents/demo.md"}:
            file = pathlib.Path(folder, path)
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(text if path == name else "Nothing here.\n", encoding="utf-8")
        done = subprocess.run([sys.executable, "-I", str(SCRIPT), *args], cwd=folder,
                              capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr


failures = []


def expect(label, result, code, text=""):
    ok = result[0] == code and text in result[1]
    print("ok  " if ok else "FAIL", label)
    if not ok:
        failures.append(label)
        print(result[1])


for line in BAD:
    line = line.replace("\x01", "\n")
    expect(f"flags: {line!r}", run(f"# Demo\n\n{line}\n"), 1, "SKILL.md:3: ")
for line in GOOD:
    expect(f"allows: {line!r}", run(f"# Demo\n\n{line}\n"), 0, "2 files checked")

expect("flags an agent file", run("Stop after 3 rounds.\n", "agents/demo.md"), 1, "demo.md:1: ")
expect("allows a front matter setting", run("---\nname: a\nmaxTurns: 8\n---\nHi.\n"), 0)
expect("flags a front matter description",
       run("---\nname: a\ndescription: >\n  Stops after 3 rounds.\n---\nHi.\n"), 1, "SKILL.md:4: ")
expect("fails when nothing matches", run("Hi.\n", args=["nothing/*.md"]), 1, "nothing was checked")

print(f"{len(failures)} failed")
sys.exit(1 if failures else 0)
