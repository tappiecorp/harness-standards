#!/usr/bin/env python3
"""Flag limits written as numbers in agent instructions (P13, no hidden numbers).

Usage: hidden_numbers.py [GLOB ...]      default: skills/*/SKILL.md agents/*.md
Exit 0: no limits found. Exit 1: a limit was found, or a pattern matched no file.

Caps, timeouts, sizes, rounds and spend belong in versioned config that code enforces.
This is a word pattern, not a reader. It flags a number when it
  - has a unit of time, money, size, share or repetition: "15 minutes", "$2", "three rounds";
  - follows a word such as "at most", "up to" or "after", with something countable: "up to 20 files";
  - is next to a word such as "timeout", "max" or "budget": "max_turns: 8";
  - is "once" or "twice" after "retry", "try" or "at most".
It skips IDs, dates, versions, links, step numbers, "at least one" and "more than one".
In front matter it reads only `description`, because the other keys are settings.
It can't see a limit that uses none of these words ("keep going until the tenth failure"),
or one in a file the prompt points to. There is no way to waive a finding: move the number
to config and name the setting instead.

Needs only Python 3.9 or later. Copy this file and test_hidden_numbers.py.
"""
import pathlib
import re
import sys

DEFAULT = ["skills/*/SKILL.md", "agents/*.md"]

WORDS = ("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
         "sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety "
         "hundred thousand").split()
NUM = r"(?<![\w.])(?:\d[\d,]*(?:\.\d+)?|(?:%s)\b)" % "|".join(WORDS)
UNIT = (r"(?:ms|s|secs?|seconds?|mins?|minutes?|h|hrs?|hours?|days?|weeks?|months?|"
        r"usd|dollars?|cents?|euros?|percent|[kmg]i?b|bytes?|kilobytes?|megabytes?|gigabytes?|"
        r"k|tokens?|rounds?|retry|retries|attempts?|tries|turns?|iterations?|loops?|cycles?)\b")
COUNTED = (r"(?:times?|failures?|failed|errors?|lines?|words?|characters?|chars|sentences?|paragraphs?|"
           r"pages?|files?|items?|findings?|comments?|agents?|subagents?|sessions?|jobs?|calls?|"
           r"commands?|commits?|tests?|runs?|steps?|prs?|pull requests?|issues?|changes?|edits?)\b")
BOUND = (r"\b(?:at most|no more than|not more than|up to|no longer than|no fewer than|fewer than|"
         r"less than|more than|at least|within|under|over|after|every|exceeds?|exceeding)")
LIMIT = (r"(?<![a-z])(?:max|maximum|min|minimum|limit|limited|cap|capped|timeout|time out|"
         r"budget|threshold|quota|ceiling)s?(?![a-z])")
GAP = r"(?:[\s:=|`*()\"'-]+(?:[a-z]+[\s:=|`*()\"'-]+){0,4}?)"  # up to four words, same sentence

RULES = [re.compile(p, re.I) for p in (
    r"(?:usd\s?|[$€£]\s?)\d[\d,.]*",
    NUM + r"\s?%",
    NUM + r"[\s-]*(?:[a-z]+\s+)?" + UNIT,
    BOUND + r"\s+(?:the\s+)?" + NUM + r"\s+(?:[a-z]+\s+){0,2}?" + COUNTED,
    r"\b(?:at most|no more than|up to)\s+" + NUM,
    LIMIT + GAP + NUM,
    NUM + r"[\s-]+(?:[a-z]+[\s-]+)?" + LIMIT,
    r"\b(?:retry|retried|try|at most|no more than|up to)\s+(?:it\s+|again\s+)?(?:once|twice)\b",
)]
# Numbers that are names, not limits. Each is blanked out, so positions stay the same.
NOT_LIMITS = [re.compile(p, f) for p, f in (
    (r"(?<=\])\([^)\s]*\)|\bhttps?://\S+", 0),
    (r"\b\d{4}-\d\d(?:-\d\d)?\b", 0),
    (r"\b(?!USD)[A-Z]{1,8}-?\d+\b(?!-)", 0),
    (r"\bv\d+(?:\.\d+)*\b|\b\d+\.\d+\.\d+\b", 0),
    (r"(?<!\w)#\d+\b", 0),
    (r"^\s*(?:>\s*)*\d+[.)](?=\s)", re.M),
    (r"\b(?:steps?|sections?|version|layers?|rows?|levels?|stages?|criteri(?:on|a)|rules?|"
     r"exit codes?|http|ports?)\s+\d+(?:(?:,|\s+(?:to|and|or))\s+\d+)*\b", re.I),
    (r"\b(?:at least|more than)\s+(?:one|1)\b", re.I),
)]
NEW_BLOCK = re.compile(r"\s*(?:$|[-*+]\s|#|\||>|```|\d+[.)]\s)")


def blank(match):
    return re.sub(r"[^\n]", "\0", match.group())


def skip_settings(text):
    """Blank every front matter key except description, keeping line numbers."""
    lines = text.split("\n")
    if lines[0].strip() != "---":
        return text
    end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), None)
    if end is None:
        return text  # never closed, so read it all as prose
    keep = False
    for i in range(1, end):
        if re.match(r"\S", lines[i]):
            keep = lines[i].startswith("description:")
        if not keep:
            lines[i] = ""
    return "\n".join(lines)


def find(text):
    """Return (line number, matched words) for every limit in one file's text."""
    text = skip_settings(text.replace("\r\n", "\n"))
    for pattern in NOT_LIMITS:
        text = pattern.sub(blank, text)
    blocks, start = [], 0
    lines = text.split("\n")
    for i in range(1, len(lines) + 1):
        if i == len(lines) or NEW_BLOCK.match(lines[i]) or not lines[i - 1].strip():
            blocks.append((start, "\n".join(lines[start:i])))
            start = i
    found = {}
    for first, block in blocks:
        # maxTurns and max_turns read as "max turns". Each change keeps line breaks in place.
        block = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", block).replace("_", " ")
        for rule in RULES:
            for match in rule.finditer(block):
                line = first + block.count("\n", 0, match.start()) + 1
                words = " ".join(match.group().replace("\0", "").split())
                found[line] = max(found.get(line, ""), words, key=len)
    return sorted(found.items())


def main(patterns):
    failed, files = False, set()
    for pattern in patterns:
        matched = {p for p in pathlib.Path().glob(pattern) if p.is_file()}
        if not matched:
            failed = True
            print(f"FAIL {pattern}: no file matches, so nothing was checked")
        files |= matched
    count = 0
    for path in sorted(files):
        for line, words in find(path.read_text(encoding="utf-8")):
            count += 1
            print(f"FAIL {path}:{line}: \"{words}\" looks like a limit. Move the number to config.")
    print(f"{len(files)} files checked, {count} lines flagged")
    return 1 if failed or count else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or DEFAULT))
