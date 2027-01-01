#!/usr/bin/env python3
"""Run the three reviews of one idea. Plain code starts, limits, logs and checks each reviewer.

Usage: python3 run_review.py --idea NAME --source DIR --claim FILE --repo DIR --runs DIR
Needs a signed-in `claude` command. Exit 0: may go to the owner as "adopt idea". Exit 1: may not.
"""
import argparse, concurrent.futures, contextlib, datetime, io, json, pathlib, re, subprocess, sys, uuid

HERE = pathlib.Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
import check_results, claim, pack  # noqa: E402


def brief(agents, review):
    text = (agents / f"idea-{review}.md").read_text(encoding="utf-8")
    return text.split("---\n", 2)[2].strip()  # drop the front matter


def review(run, name, a, cfg):
    folder = pack.main(["--run", str(run), "--idea", a.idea, "--review", name, "--source", a.source, "--repo", a.repo,
                        "--own-entry", a.own_entry, "--claim", a.claim])
    r = cfg["runner"]
    cmd = [a.claude, "-p", "Review the idea in this folder. Reply with the JSON object only: no other text and no code fence.",
           "--system-prompt", brief(pathlib.Path(a.agents), name), "--model", r["model"],
           "--tools", ",".join(r["tools"]), "--restricted", "--safe-mode", "--strict-mcp-config",
           "--permission-prompts", "none", "--session-id", str(uuid.uuid4()), "--no-session-persistence",
           "--max-budget-usd", str(r["max_usd_per_review"]), "--output-format", "stream-json", "--verbose"]
    log = run / "logs" / f"{name}.jsonl"
    log.parent.mkdir(exist_ok=True)
    with log.open("w", encoding="utf-8") as out:
        try:
            subprocess.run(cmd, cwd=folder, stdin=subprocess.DEVNULL, stdout=out, timeout=r["timeout_seconds"])
        except (subprocess.TimeoutExpired, OSError) as e:
            print(f"{name}: {e}", file=sys.stderr)  # the log has no normal end, which the checker blocks
    for line in log.read_text(encoding="utf-8").splitlines():
        with contextlib.suppress(ValueError):
            e = json.loads(line)
            if e.get("type") == "result" and isinstance(e.get("result"), str):
                (run / "results" / f"{name}.json").write_text(e["result"], encoding="utf-8")


def costs(run, cap):
    """Say what each reviewer cost, as reported by the claude command in its log."""
    lines, total = [], 0.0
    for log in sorted((run / "logs").glob("*.jsonl")):
        cost = None
        for line in log.read_text(encoding="utf-8").splitlines():
            with contextlib.suppress(ValueError):
                e = json.loads(line)
                if e.get("type") == "result":
                    cost = e.get("total_cost_usd")
        if cost is None:
            lines.append(f"COST {log.stem}: not reported; it may be up to the ${cap:.2f} cap")
        else:
            total += cost
            lines.append(f"COST {log.stem}: ${cost:.2f} of ${cap:.2f} cap")
    return "\n".join(lines + [f"COST total reported: ${total:.2f}"])


def main():
    p = argparse.ArgumentParser()
    for name in ("idea", "source", "repo", "runs"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--agents", default=str(SKILL.parent.parent / "agents"))
    p.add_argument("--claude", default="claude")
    p.add_argument("--own-entry", default="")
    p.add_argument("--claim", default="", help="the idea's claim; only test ideas may leave it out")
    a = p.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a.idea):
        sys.exit("the idea name must be lowercase words joined by hyphens")
    if not pathlib.Path(a.claim).is_file():
        if claim.needed(a.idea):
            sys.exit("no claim: say what we would take, what it should prevent and where it would go")
        a.claim = ""
    cfg = json.loads((SKILL / "config.json").read_text())
    runs = pathlib.Path(a.runs).resolve()
    rounds = len(list((runs / a.idea).glob("round-*")))
    if rounds >= cfg["runner"]["max_rounds"]:
        sys.exit(f"{a.idea} has had {rounds} rounds, which is the limit; the owner decides now")
    run = runs / a.idea / f"round-{rounds + 1}"
    run.mkdir(parents=True)
    review(run, "viability", a, cfg)
    try:
        rejected = json.loads((run / "results" / "viability.json").read_text())["recommendation"] == "reject"
        ready = not rejected
    except (OSError, ValueError, KeyError, TypeError):
        ready = False
    if ready:
        with concurrent.futures.ThreadPoolExecutor() as pool:
            list(pool.map(lambda n: review(run, n, a, cfg), ("security", "challenge")))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            code = check_results.main(run)
        except Exception as e:  # fail closed
            print(f"BLOCK: checker error: {e}")
            code = 1
        print(costs(run, cfg["runner"]["max_usd_per_review"]))
    (run / "report.txt").write_text(out.getvalue(), encoding="utf-8")
    with (runs / "log.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                            "idea": a.idea, "round": rounds + 1, "may_adopt": code == 0}) + "\n")
    print(out.getvalue(), end="")
    return code


if __name__ == "__main__":
    sys.exit(main())
