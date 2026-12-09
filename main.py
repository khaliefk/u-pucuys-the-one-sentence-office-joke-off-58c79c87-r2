"""Entry for The One-Sentence Office Joke-Off.

The premise is the hybrid-office absurdity anyone on a Monday stand-up
has lived: you travel to the office in person, sit ten feet from your
coworkers, then join them on a video call and mute yourself so the
room does not echo back through the laptops. The office then gives
that ritual a proud name, collaboration, and the tag lands on that
label. The echo detail is the proof the scene is real; the final word
is the verdict the joke has been building toward.

The program writes the joke, unchanged, to /output/entry.txt and
prints it. Output is deterministic: fixed text, no timestamps, no
randomness, and the file is replaced atomically so a reader never
sees a half-written entry.
"""

import os
import tempfile
from pathlib import Path

# Gate limits from the kit rules: UTF-8 text, 1 to 199 characters,
# not only whitespace, exactly one sentence.
MIN_CHARS = 1
MAX_CHARS = 199
TERMINAL_PUNCTUATION = ".!?"

# The joke is built from its three beats so each beat can be checked
# on its own: the commute sets the scene, the echo explains the mute,
# and the tag names the absurdity. Only the tag carries the sentence
# terminator, which keeps the whole entry at one sentence.
SCENE = "I commute in to mute myself on calls with coworkers ten feet away"
ECHO_REASON = "so we don't echo"
TAG = "and we call that collaboration."

JOKE = f"{SCENE} {ECHO_REASON}, {TAG}"

OUTPUT_PATH = Path("/output/entry.txt")
FALLBACK_PATH = Path("entry.txt")


def check_part(name: str, part: str) -> None:
    """Reject a beat that would break the one-sentence shape."""
    if not part.strip():
        raise ValueError(f"{name} must not be empty or only whitespace")
    if part != part.strip():
        raise ValueError(f"{name} must not carry leading or trailing space")
    if "  " in part:
        raise ValueError(f"{name} must not contain double spaces")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in part):
        raise ValueError(f"{name} must not contain control characters")


def check(text: str) -> None:
    """Validate the assembled joke against the kit gate, strictly."""
    check_part("scene", SCENE)
    check_part("echo reason", ECHO_REASON)
    check_part("tag", TAG)
    for name, part in (("scene", SCENE), ("echo reason", ECHO_REASON)):
        if any(ch in TERMINAL_PUNCTUATION for ch in part):
            raise ValueError(f"{name} must not end the sentence early")
    if not TAG.endswith("."):
        raise ValueError("tag must carry the single sentence terminator")

    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(f"entry must be {MIN_CHARS} to {MAX_CHARS} characters")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if text != text.strip():
        raise ValueError("entry must not carry leading or trailing space")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if text.encode("utf-8").decode("utf-8") != text:
        raise ValueError("entry must round-trip as UTF-8")
    endings = [ch for ch in text if ch in TERMINAL_PUNCTUATION]
    if len(endings) != 1 or not text.endswith(endings[0]):
        raise ValueError("entry must be exactly one sentence")
    if text != JOKE:
        raise ValueError("entry must match the fixed joke text")


def write_atomically(target: Path, text: str) -> Path:
    """Write via a temp file in the same directory, then replace.

    The replace is atomic on the same filesystem, so entry.txt always
    holds either the previous complete joke or the new one, never a
    partial write.
    """
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=target.parent, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        # mkstemp makes the temp file owner-only (0600). The grader
        # reads entry.txt as a different user, so widen the mode
        # before the replace or the output looks unreadable.
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    return target


def write_entry(text: str) -> Path:
    try:
        return write_atomically(OUTPUT_PATH, text)
    except OSError:
        return write_atomically(FALLBACK_PATH, text)


def main() -> None:
    check(JOKE)
    write_entry(JOKE)
    print(JOKE)


if __name__ == "__main__":
    main()
