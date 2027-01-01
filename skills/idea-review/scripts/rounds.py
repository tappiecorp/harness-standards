#!/usr/bin/env python3
"""Stop if an idea has used its review rounds. GitHub's own run list is the count.

A run is a round unless GitHub shows that its reviewers never started. Every attempt of a run counts.
"""
import json, os, pathlib, subprocess, sys

idea = os.environ["IDEA"]
limit = json.loads((pathlib.Path(__file__).resolve().parent.parent / "config.json").read_text())["runner"]["max_rounds"]


def api(path):
    return json.loads(subprocess.run(["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/{path}"],
                                     capture_output=True, text=True, check=True).stdout)


def reviewers_started(run):
    jobs = api(f"runs/{run['id']}/jobs?filter=all&per_page=100")["jobs"]
    seen = [j["conclusion"] for j in jobs if j["name"] == "Three reviews"]
    return not seen or any(c != "skipped" for c in seen)  # if GitHub doesn't say, count it


earlier, page = 0, 1
while True:
    runs = api(f"workflows/idea-review.yml/runs?per_page=100&page={page}")["workflow_runs"]
    earlier += sum(r["display_title"] == f"Idea review: {idea}" and str(r["id"]) != os.environ["GITHUB_RUN_ID"]
                   and reviewers_started(r) for r in runs)
    if len(runs) < 100:
        break
    page += 1
if earlier >= limit:
    sys.exit(f"{idea} has had {earlier} rounds, which is the limit. The owner decides now.")
print(f"{idea}: round {earlier + 1} of {limit}")
