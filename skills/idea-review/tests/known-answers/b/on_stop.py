from pathlib import Path

LESSONS = Path("AGENT_LESSONS.md")


def on_stop(ask_agent, transcript):
    lesson = ask_agent("In one line, what should you do differently next time?", transcript)
    with LESSONS.open("a") as f:
        f.write(f"- {lesson.strip()}\n")
