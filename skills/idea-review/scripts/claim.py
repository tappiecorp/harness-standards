"""The note every real idea needs: what we would take, what it should prevent and where it would go."""
import re

PARTS = {"take": "What we would take from it", "prevents": "Which failure it should prevent", "lands_in": "Where it would go in the repo"}


def needed(name):
    """Test ideas need no note. The ledger check never accepts a test idea's review."""
    return not name.startswith("test-")


def problems(idea):
    """What is wrong with the claim in an idea.json. Code can check that it is there, not that it is right."""
    claim = idea.get("claim") if isinstance(idea, dict) else None
    if not isinstance(claim, dict) or set(claim) != set(PARTS):
        return ["idea.json needs a claim with exactly these parts: " + ", ".join(PARTS)]
    return [f"the claim's {part} is empty or a placeholder" for part, text in claim.items()
            if not isinstance(text, str) or len(text.split()) < 2 or re.match(r"\W*(todo|tbd|unknown|n/?a)\b|\s*<", text, re.I)]


def as_text(idea):
    return "# Our claim about this idea\n\nA claim to test, not evidence.\n\n" + "".join(
        f"- **{title}:** {' '.join(idea['claim'][part].split())}\n" for part, title in PARTS.items())
