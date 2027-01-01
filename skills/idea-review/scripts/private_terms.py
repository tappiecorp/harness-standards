"""Find terms from PRIVATE_TERMS in text. Both checks that use the list share this one rule."""
import os, re


def found(private, text):
    """Logs hold text as JSON, where a line break is a backslash and an n, so look with those removed too."""
    return bool(private.search(text) or private.search(re.sub(r"\\+(u[0-9a-fA-F]{4}|[A-Za-z])", " ", text)))


def pattern():
    """A term must stand alone, so a short one doesn't match inside a hash or a longer word. None if unset."""
    terms = [t.strip() for t in os.environ.get("PRIVATE_TERMS", "").split(",") if t.strip()]
    edge = lambda t: ("(?<![A-Za-z0-9])" if t[0].isalnum() else "") + re.escape(t) + ("(?![A-Za-z0-9])" if t[-1].isalnum() else "")
    return re.compile("|".join(map(edge, terms)), re.I) if terms else None
