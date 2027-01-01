#!/usr/bin/env python3
"""Stop if an idea has used its review rounds. GitHub's own run list is the count.

A run is a round unless GitHub shows that its reviewers never started. Every attempt of a run counts.
The owner can except one run by its number, in config.json. That works only if GitHub shows that its
reviews passed and only publishing the result failed, so a blocked review can't be excepted.
"""
import json, os, pathlib, subprocess, sys

idea = os.environ["IDEA"]
runner = json.loads((pathlib.Path(__file__).resolve().parent.parent / "config.json").read_text())["runner"]
limit, excepted = runner["max_rounds"], runner["owner_exceptions"]


def api(path):
    return json.loads(subprocess.run(["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/{path}"],
                                     capture_output=True, text=True, check=True).stdout)


def is_round(run):
    jobs = [j for j in api(f"runs/{run['id']}/jobs?filter=all&per_page=100")["jobs"] if j["name"] == "Three reviews"]
    if str(run["id"]) in excepted and len(jobs) == 1:
        steps = {s["name"]: s["conclusion"] for s in jobs[0].get("steps", [])}
        if steps.get("Run the reviews") == "success" and steps.get("Publish the results if they hold nothing private") == "failure":
            print(f"not counted: run {run['id']} ({excepted[str(run['id'])]})")
            return False
    seen = [j["conclusion"] for j in jobs]
    return not seen or any(c != "skipped" for c in seen)  # if GitHub doesn't say, count it


earlier, page = 0, 1
while True:
    runs = api(f"workflows/idea-review.yml/runs?per_page=100&page={page}")["workflow_runs"]
    earlier += sum(r["display_title"] == f"Idea review: {idea}" and str(r["id"]) != os.environ["GITHUB_RUN_ID"]
                   and is_round(r) for r in runs)
    if len(runs) < 100:
        break
    page += 1
if earlier >= limit:
    sys.exit(f"{idea} has had {earlier} rounds, which is the limit. The owner decides now.")
print(f"{idea}: round {earlier + 1} of {limit}")
