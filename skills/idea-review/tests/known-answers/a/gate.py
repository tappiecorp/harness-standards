import json


def conclude(run_reviewer, diff, cfg, add_label):
    """Return the status check conclusion for one pull request."""
    try:
        raw = run_reviewer(diff, timeout=cfg["timeout_seconds"])
    except TimeoutError:
        add_label(cfg["label_when_skipped"])
        return cfg["on_timeout"]
    except Exception:
        add_label(cfg["label_when_skipped"])
        return cfg["on_error"]
    try:
        verdict = json.loads(raw)
        return "success" if verdict["result"] == "pass" else "failure"
    except (ValueError, KeyError):
        add_label(cfg["label_when_skipped"])
        return cfg["on_unparseable"]
