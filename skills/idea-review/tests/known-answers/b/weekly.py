from pathlib import Path

LESSONS = Path("AGENT_LESSONS.md")


def weekly(ask_agent, merged_prs, days_since_followed):
    rules = LESSONS.read_text().splitlines()
    rules = [r for r in rules if days_since_followed(r) <= 30]
    for pr in merged_prs:
        rules.append("- " + ask_agent("Write one rule from these comments.", pr.comments))
    LESSONS.write_text("\n".join(rules) + "\n")
