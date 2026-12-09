"""Entry for The One-Sentence Office Joke-Off.

Writes a single office-life joke to /output/entry.txt. The joke is one
sentence about hybrid office life: commuting in, then muting on a call
with coworkers who are sitting ten feet away.
"""

from pathlib import Path

JOKE = (
    "I commute in to mute myself on calls with coworkers ten feet away "
    "so we don't echo, and we call that collaboration."
)


def check(text: str) -> None:
    if not 1 <= len(text) <= 199:
        raise ValueError("entry must be 1 to 199 characters")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if text.encode("utf-8").decode("utf-8") != text:
        raise ValueError("entry must round-trip as UTF-8")
    endings = [ch for ch in text if ch in ".!?"]
    if len(endings) != 1 or not text.endswith(endings[0]):
        raise ValueError("entry must be exactly one sentence")


def write_entry(text: str) -> Path:
    target = Path("/output/entry.txt")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        return target
    except OSError:
        fallback = Path("entry.txt")
        fallback.write_text(text, encoding="utf-8")
        return fallback


def main() -> None:
    check(JOKE)
    write_entry(JOKE)
    print(JOKE)


if __name__ == "__main__":
    main()
