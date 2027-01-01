#!/usr/bin/env python3
"""Stop if an idea has used its review rounds. GitHub's own run list is the count."""
import json, os, pathlib, subprocess, sys

idea = os.environ["IDEA"]
limit = json.loads((pathlib.Path(__file__).resolve().parent.parent / "config.json").read_text())["runner"]["max_rounds"]
earlier, page = 0, 1
while True:
    runs = json.loads(subprocess.run(
        ["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/workflows/idea-review.yml/runs?per_page=100&page={page}"],
        capture_output=True, text=True, check=True).stdout)["workflow_runs"]
    earlier += sum(r["display_title"] == f"Idea review: {idea}" and r["conclusion"] != "skipped"
                   and str(r["id"]) != os.environ["GITHUB_RUN_ID"] for r in runs)
    if len(runs) < 100:
        break
    page += 1
if earlier >= limit:
    sys.exit(f"{idea} has had {earlier} rounds, which is the limit. The owner decides now.")
print(f"{idea}: round {earlier + 1} of {limit}")
