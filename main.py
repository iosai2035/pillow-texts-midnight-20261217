#!/usr/bin/env python3
"""Your Pillow Texts You at Midnight.

A compact one-liner engine. It holds a field of original candidate
midnight texts, all written in the voice of the pillow itself, scores
them deterministically on the qualities a deadpan comedy editor would
reward, and writes the single winner to /output/entry.txt (falling
back to ./entry.txt when /output is not writable) while also printing
it.

Scoring rewards:
  * a true, specific observation only a pillow could make
    (a phone buzzing underneath it, being punched into shape, a head
    migrating to the last inch, a seam printed on a cheek);
  * a setup that installs an expectation and a hinge word
    (``except``, ``but``, ``somehow``, ``so``) that reinterprets it;
  * the funniest word landing last, with a clean closing period;
  * economy: roughly 12-25 words, no trailing qualifier, no second
    joke bolted on.

Scoring penalises well-worn sleep material (the cold side, generic
drool, generic snoring, "sleep on it", fluff puns), greeting-card
sentiment, over-length, and lines that could have been sent by anyone
rather than by this particular pillow.
"""

from __future__ import annotations

import os
import re
import sys

MAX_CHARS = 140
OUTPUT_PATH = "/output/entry.txt"
FALLBACK_PATH = "entry.txt"

# ---------------------------------------------------------------------------
# The field: original candidate lines, each a midnight text from the pillow.
# ---------------------------------------------------------------------------
CANDIDATES: tuple[str, ...] = (
    "Please take your phone out from under me; every buzz makes me think you finally want to talk.",
    "You text everyone at midnight except me, and I am literally holding up your entire head.",
    "You punched me into shape, then slept on my very edge, so forgive me if I feel used.",
    "You drool in exactly the same spot every night, which I choose to read as a signature.",
    "At 3 a.m. your head migrates to my last inch, as if the remaining ninety percent insulted you.",
    "You folded me in half for a phone call, so technically I am now in a long-distance relationship.",
    "You chose the other pillow tonight, so I will lie here perfectly fluffed and emotionally available.",
    "You hug me when you are sad and punch me when you are comfortable, and I have decided that is love.",
    "Please stop texting your ex from on top of me; I can feel every bad decision vibrate.",
    "You whispered 'one more episode' into me at midnight, and I have been holding that lie ever since.",
    "Your ear was folded under you for six hours, so yes, I heard everything it did not.",
    "You keep apologising to the cat you kicked, but I took the knee to the face in silence.",
    "I am not flat; I am simply exhausted from being punched into a personality every night.",
    "You slept with your mouth open on me again, so I now know what your dreams taste like.",
    "Stop using me to muffle your crying; I am soft, not soundproof, and I am worried.",
    "Every night you rearrange me for ten minutes, then sleep on the corner like a guest.",
    "I have memorised the exact weight of your head, which is more commitment than your last relationship.",
    "You drooled, I stayed, and somehow you still woke up calling me lumpy.",
    "You woke up with my seam printed on your cheek, so consider us officially matching.",
    "I held your head through the breakup, the flu, and that haircut, so yes, I am family now.",
    "You keep flipping me like I have a better side, but emotionally, this is all there is.",
    "Your head left at dawn, but the warm dent you made is still here asking questions.",
    "You said you needed space, then took ninety percent of me and left my corner to the bed.",
    "You turned me sideways, hugged me like a person, then snored into my seam like a stranger.",
    "Sweet dreams, sleep tight, and remember that I will always be here for you.",
    "Just sleep on it, find my cold side, and everything will feel fluffier in the morning.",
    "You snore, you drool, you steal the blankets, and somehow I am the one who is too soft.",
    "After eight hours of your head, the least you could do is learn my name.",
    "You propped me against the headboard to watch a film, then fell asleep on your own arm.",
    "The phone under me has buzzed forty times tonight, and not once was it good news.",
    "You keep one hand under me all night, so technically we have been holding hands since Tuesday.",
    "You put me over your face when the alarm goes off, which is not the hug I had in mind.",
    "Every morning you leave a warm dent in me and act like we never met.",
    "You spend ten minutes arranging me perfectly, then sleep on my last inch like a paying guest.",
)

# Details only a pillow is positioned to know. A line with none of these
# could have been texted by anyone, so it cannot win.
PILLOW_SPECIFIC: tuple[str, ...] = (
    "under me", "on top of me", "my edge", "my last inch", "folded me",
    "punched me", "punch me", "other pillow", "my seam", "your head",
    "weight of your head", "corner", "ninety percent", "same spot",
    "muffle", "headboard", "flipping me", "rearrange me", "warm dent",
    "holding up", "held your head", "buzz", "vibrate", "ear was folded",
    "mouth open on me", "knee to the face", "hug me", "hugged me",
    "punched into", "calling me lumpy", "whispered", "hand under me",
    "over your face", "arranging me", "dent in me", "phone under me",
    "last inch",
)

# Two-word closing beats: sometimes the punch is a phrase, not a word,
# and it must still be the very last thing before the period.
STRONG_CLOSING_PHRASES: tuple[str, ...] = (
    "insulted you", "want to talk", "entire head", "never met",
    "paying guest", "since tuesday", "had in mind",
)

# Hinge words that turn a setup into a twist.
HINGES: tuple[str, ...] = (
    "except", "but", "somehow", "so ", "then", "technically", "which",
    "as if", "still", "yet", "instead",
)

# Strong closing words: the last beat should land, not trail off.
STRONG_ENDINGS: frozenset[str] = frozenset({
    "talk", "head", "used", "signature", "insulted", "relationship",
    "available", "love", "vibrate", "ever", "silence", "personality",
    "like", "worried", "guest", "lumpy", "matching", "now", "name",
    "arm", "news", "questions", "bed", "stranger", "soft",
})

# Well-worn sleep jokes and greeting-card filler: heavily penalised.
WORN_PHRASES: tuple[str, ...] = (
    "cold side", "sleep on it", "fluffier", "fluffy", "sweet dreams",
    "sleep tight", "steal the blankets", "always be here for you",
    "dream big", "rest easy",
)

# Trailing qualifiers that soften the final beat.
WEAK_TAILS: tuple[str, ...] = (
    "in the morning", "ever since", "for you", "somehow", "maybe",
    "probably", "i guess", "or something",
)


def validate(line: str) -> bool:
    """Return True iff *line* satisfies the competition gate.

    Gate: UTF-8 text, 1-140 characters, not whitespace, exactly one
    line, and finishing with a period.
    """
    if not isinstance(line, str):
        return False
    try:
        line.encode("utf-8")
    except UnicodeEncodeError:
        return False
    if not (1 <= len(line) <= MAX_CHARS):
        return False
    if not line.strip():
        return False
    if "\n" in line or "\r" in line:
        return False
    if line != line.strip():
        return False
    return line.endswith(".")


def _words(line: str) -> list[str]:
    return re.findall(r"[A-Za-z']+", line.lower())


def score(line: str) -> float:
    """Deterministically score one candidate line. Higher is funnier."""
    if not validate(line):
        return float("-inf")

    lower = line.lower()
    words = _words(line)
    total = 0.0

    # Pillow-specificity: the observation only this sender could make.
    # First marker is worth most; extra markers add diminishing value.
    hits = sum(1 for marker in PILLOW_SPECIFIC if marker in lower)
    if hits == 0:
        total -= 30.0
    else:
        total += 18.0 + 4.0 * min(hits - 1, 3)

    # Voice: the pillow speaking to its owner, in first person.
    if re.search(r"\b(i|me|my)\b", lower):
        total += 6.0
    if re.search(r"\byou(r)?\b", lower):
        total += 4.0

    # Twist: a hinge that reinterprets the setup.
    if any(hinge in lower for hinge in HINGES):
        total += 10.0
    # A semicolon or em-dash pause often marks the turn.
    if ";" in line or "—" in line:
        total += 3.0

    # Specificity: concrete nouns, numbers and clock times read true.
    if re.search(r"\b\d", line):
        total += 4.0
    if "midnight" in lower or "3 a.m" in lower:
        total += 3.0

    # Economy: 12-25 words is the sweet spot; every extra word must earn
    # its place, and very short lines rarely install a setup.
    count = len(words)
    if 12 <= count <= 25:
        total += 10.0
    elif count < 12:
        total -= (12 - count) * 1.5
    else:
        total -= (count - 25) * 2.0

    # Character length: room for a setup and a turn, nothing spare.
    if 60 <= len(line) <= 115:
        total += 6.0
    elif len(line) > 115:
        total -= (len(line) - 115) * 0.15

    # Last beat: funniest word last, cleanly closed by the period.
    last_word = words[-1] if words else ""
    if last_word in STRONG_ENDINGS:
        total += 8.0
    if any(lower[:-1].endswith(phrase) for phrase in STRONG_CLOSING_PHRASES):
        total += 8.0
    if any(lower[:-1].endswith(tail) for tail in WEAK_TAILS):
        total -= 8.0

    # Penalise worn material and generic complaints.
    for phrase in WORN_PHRASES:
        if phrase in lower:
            total -= 25.0
    if "snore" in lower and "seam" not in lower:
        total -= 6.0  # generic snoring, unless made specific
    if "drool" in lower and "same spot" not in lower:
        total -= 6.0  # generic drool, unless pinned to one exact spot

    return total


def ranked(candidates: tuple[str, ...] = CANDIDATES) -> list[tuple[float, str]]:
    """Return candidates paired with scores, best first.

    Ties break toward the shorter line, then alphabetically, so the
    tournament result is fully deterministic.
    """
    scored = [(score(line), line) for line in candidates if validate(line)]
    scored.sort(key=lambda pair: (-pair[0], len(pair[1]), pair[1]))
    return scored


def choose_winner(candidates: tuple[str, ...] = CANDIDATES) -> str:
    """Return the winning line from the scored tournament."""
    board = ranked(candidates)
    if not board:
        raise ValueError("no candidate satisfies the gate")
    return board[0][1]


def write_entry(line: str, output_path: str = OUTPUT_PATH,
                fallback_path: str = FALLBACK_PATH) -> str:
    """Write *line* to the output path, falling back if unwritable.

    Returns the path actually written.
    """
    if not validate(line):
        raise ValueError(f"line fails the gate: {line!r}")
    try:
        directory = os.path.dirname(output_path)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as handle:
            handle.write(line + "\n")
        return output_path
    except OSError:
        with open(fallback_path, "w", encoding="utf-8") as handle:
            handle.write(line + "\n")
        return fallback_path


def main(argv: list[str] | None = None) -> int:
    """Pick the winner, write it out, and print it."""
    del argv  # no arguments; the tournament is deterministic
    winner = choose_winner()
    write_entry(winner)
    print(winner)
    return 0


if __name__ == "__main__":
    sys.exit(main())
