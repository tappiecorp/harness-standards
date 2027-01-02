#!/usr/bin/env python3
"""Run the One task check again on every open pull request, because an issue has changed.

python3 -I recheck_tasks.py    with GITHUB_REPOSITORY and GH_TOKEN set

It reads nothing that people wrote: no titles, no descriptions. It can't pass a check, only ask for a new answer.
GitHub keeps the same commit for a repeated run, but one-task.yml always takes its script from the newest main.
Checks that have ended are started again first, so one that is stuck can't hold up the rest.
Exit 0: every check was started again. Exit 1: at least one wasn't. A pull request from a fork can't cause exit 1, or
a stranger's old pull request would keep this red and hide a real failure.
"""
import json, os, subprocess, sys, time

WAIT = 10  # seconds between looks at checks that are still running
DEADLINE = 480  # seconds for all of them together; the workflow stops after 10 minutes


def api(path, *args):
    p = subprocess.run(["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/{path}", *args],
                       capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr.strip() or p.stdout.strip())
    return json.loads(p.stdout or "null")


def open_pulls():
    """Number, newest commit and whether the branch is in this repository, for each open pull request."""
    found, page = [], 1
    while True:
        more = api(f"pulls?state=open&per_page=100&page={page}")
        found += [(p["number"], p["head"]["sha"],
                   (p["head"]["repo"] or {}).get("full_name") == os.environ["GITHUB_REPOSITORY"]) for p in more]
        if len(more) < 100:
            return found
        page += 1


def restarted(number, sha):
    """Start the pull request's newest run again. False: it is still going, and may have read the old issue."""
    runs = api(f"actions/workflows/one-task.yml/runs?event=pull_request_target&head_sha={sha}&per_page=100")["workflow_runs"]
    runs = [r for r in runs if r["display_title"] == f"One task: #{number}"]
    if not runs:
        raise RuntimeError("no run of its own on its newest commit; edit its description to start one")
    run = max(runs, key=lambda r: r["id"])
    if run["status"] != "completed":
        return False
    api(f"actions/runs/{run['id']}/rerun", "-X", "POST")
    return True


if __name__ == "__main__":
    failed, left, end = False, open_pulls(), time.monotonic() + DEADLINE
    while left:
        waiting = []
        for number, sha, ours in left:
            try:
                if restarted(number, sha):
                    print(f"#{number}: started again")
                elif time.monotonic() < end:
                    waiting.append((number, sha, ours))
                else:
                    raise RuntimeError("its last run didn't end in time")
            except Exception as e:  # go on with the others
                failed = failed or ours
                print(f"#{number}: {'FAIL' if ours else 'fork, not started'}: {e}")
        left = waiting
        if left:
            time.sleep(WAIT)
    sys.exit(1 if failed else 0)
