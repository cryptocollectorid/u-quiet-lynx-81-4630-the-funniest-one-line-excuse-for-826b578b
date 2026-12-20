#!/usr/bin/env python3
"""Write the funniest one-line excuse for forgetting a birthday.

The entry is exactly one line of at most 200 characters, written to
``/output/entry.txt`` by default.  Set ``ENTRY_OUTPUT_PATH`` to override
the destination (useful for local testing).

Drafts considered before picking the winner (pairwise: funniest, most
human, most original):

- "I set three reminders, snoozed every one like it was someone else's
  job, and woke up today fully convinced I'd already wished you happy
  birthday."
- "My calendar reminded me, I said 'nice,' then walked into another
  room and forgot why I was alive, let alone your birthday."
- "I remembered your birthday, panicked about what to write, drafted
  14 texts, and somehow sent none of them like a coward with Wi-Fi."
- "I bought you a gift and hid it so well that now neither of us knows
  where it is, so technically we're both surprised."

The winner won on the twist: the guilt itself becomes the celebration,
which is the most painfully human failure mode of the bunch.  The
specifics do the comedic work -- "2 a.m." pins the remembering to the
one hour when texting would be its own offence, "somehow" admits the
logic never quite closed, and "count as celebrating you" reframes
doing nothing as a (terrible) gift.  At 121 characters it also leaves
comfortable headroom under the 200-character gate, so no punch is
spent on padding.

Output contract: the file contains the entry followed by a single
trailing newline -- exactly one non-empty line, byte-for-byte the
string in ``ENTRY``.  ``main()`` verifies that by reading the file
back before reporting success.
"""

import os
from pathlib import Path

# The entry: one line, 121 characters (gate: 1-200).
ENTRY = (
    "I remembered your birthday at 2 a.m., felt awful about forgetting "
    "it, and somehow let the guilt count as celebrating you."
)

MAX_CHARS = 200
DEFAULT_OUTPUT_PATH = "/output/entry.txt"


def validate(line: str) -> None:
    """Raise ValueError unless *line* is one clean line of 1-200 chars.

    Beyond the gate itself (non-empty, single line, length cap), this
    rejects the quiet ways a one-liner can still be malformed: padding
    whitespace that would change the character count a judge sees, tabs
    or other control characters smuggled inside the line, doubled
    spaces from a sloppy edit, and a missing sentence-ending mark --
    an excuse should at least land as a complete sentence.
    """
    if not line:
        raise ValueError("entry must not be empty")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be exactly one line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars, max is {MAX_CHARS}")
    if line != line.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if "  " in line:
        raise ValueError("entry must not contain doubled spaces")
    bad = [ch for ch in line if ord(ch) < 32 or ord(ch) == 127]
    if bad:
        raise ValueError(f"entry contains control characters: {bad!r}")
    if line[-1] not in ".!?":
        raise ValueError("entry should end with sentence punctuation")


def main() -> None:
    """Validate, write, and read back the entry to verify it landed.

    The write is atomic: the entry goes to a sibling temp file first
    and is then renamed over the destination, so a crash mid-write can
    never leave a truncated entry behind.  An empty
    ``ENTRY_OUTPUT_PATH`` is treated as unset rather than as a path.
    """
    validate(ENTRY)

    override = os.environ.get("ENTRY_OUTPUT_PATH", "").strip()
    output_path = Path(override or DEFAULT_OUTPUT_PATH)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = output_path.with_name(output_path.name + ".tmp")
    try:
        tmp_path.write_text(ENTRY + "\n", encoding="utf-8")
        tmp_path.replace(output_path)
    finally:
        # No-op once replace() has moved the temp file into place.
        tmp_path.unlink(missing_ok=True)

    # Read-back verification: exactly one non-empty line, unchanged.
    written = output_path.read_text(encoding="utf-8")
    lines = [line for line in written.splitlines() if line.strip()]
    if lines != [ENTRY]:
        raise RuntimeError(f"read-back mismatch: {lines!r} != {[ENTRY]!r}")
    validate(lines[0])

    print(f"Wrote {len(ENTRY)}-character entry to {output_path}:")
    print(ENTRY)


if __name__ == "__main__":
    main()
