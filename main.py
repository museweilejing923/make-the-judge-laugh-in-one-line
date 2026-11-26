#!/usr/bin/env python3
"""One-line joke writer for the make.fun judge bounty.

This program exists to do exactly one thing: carry a single fixed
punchline through a table of small named checks, and only then write
it out to /output/entry.txt. Nothing is read from the outside world,
nothing is generated on the fly, and nothing about the output can
change between runs.

The bounty asks for one funny line of at most 200 characters, on any
topic. The judge compares entries two at a time and favours surprise,
tightness, freshness and a clean read. That is why this entry is built
as a three-step shrink -- meeting, then email, then shrug, then a
resignation nobody saw coming -- with each step smaller than the one
before it, so the joke keeps tightening instead of sprawling.
"""

import sys
from pathlib import Path

LINE = (
    "The meeting could have been an email. The email could "
    "have been a shrug. The shrug could have been my resignation."
)
LIMIT = 200
DESTINATION = Path("/output/entry.txt")
KEYWORDS = ("meeting", "email", "shrug")
PHRASE = "could have been"


def report_error(detail):
    """Print a validation failure to stderr; the caller exits 1."""
    print(f"error: {detail}", file=sys.stderr)
    return 1


def check_present(candidate):
    # A blank submission is not a joke: reject empty strings and
    # strings that are only spaces, tabs or newlines.
    if candidate is None or candidate.strip() == "":
        return "entry is empty or only whitespace"
    return None


def check_within_limit(candidate):
    # Count every character, spaces and punctuation included.
    total = len(candidate)
    if total > LIMIT:
        return (
            f"entry is {total} characters, "
            f"which is over the {LIMIT} character limit"
        )
    return None


def check_tidy(candidate):
    # The entry is one line with single spaces: no padding at the
    # ends, no doubled spaces inside, and no line breaks or tabs.
    if candidate.strip() != candidate:
        return "entry has leading or trailing whitespace"
    if "  " in candidate:
        return "entry has a double space"
    if any(mark in candidate for mark in ("\n", "\r", "\t")):
        return "entry spans more than one line"
    return None


def check_has_letters(candidate):
    # Punctuation alone is not a line, and neither is a bare number:
    # at least one real letter has to be in there.
    letters = [symbol for symbol in candidate if symbol.isalpha()]
    if len(letters) == 0:
        return "entry has no letters"
    return None


def check_no_controls(candidate):
    # Control characters (anything below space in the ASCII table)
    # are invisible junk; a clean one-liner must not contain any.
    bad = [symbol for symbol in candidate if ord(symbol) < 32]
    if bad:
        return "entry contains a control character"
    return None


def check_final_stop(candidate):
    # The line is three finished sentences, so the last character
    # has to be the full stop that closes the third one.
    if candidate[-1] != ".":
        return "entry must end with a full stop"
    return None


def check_long_enough(candidate):
    # Eight words is the floor: anything shorter cannot fit the
    # meeting -> email -> shrug -> resignation chain.
    words = candidate.split()
    if len(words) < 8:
        return "entry has fewer than 8 words, too short to land"
    return None


def check_three_step_shrink(candidate):
    """The joke must escalate in exactly three short sentences.

    Split on full stops and drop the empty tail after the final one:
    what is left has to be three sentences, and every one of them
    has to carry the shrinking phrase, so the chain never breaks.
    """
    raw_pieces = candidate.split(".")
    sentences = [piece.strip() for piece in raw_pieces if piece.strip()]
    if len(sentences) != 3:
        return "entry must be exactly three sentences"
    broken = [piece for piece in sentences if PHRASE not in piece]
    if broken:
        return "each sentence must repeat the shrinking phrase"
    return None


def check_keywords(candidate):
    # The chain is only funny if it names the three things being
    # shrunk: the meeting, the email and the shrug. The check is
    # case-insensitive, and it names every keyword that is missing.
    lowered = candidate.lower()
    missing = [word for word in KEYWORDS if word not in lowered]
    if missing:
        return f"entry is missing keyword(s): {', '.join(missing)}"
    return None


# The rule table, in the order the checks run. The names are only
# labels for humans reading a failure; the first function that
# returns a message stops the run, and that message is what the
# program reports. Shape checks (the three-step shrink and the
# keywords) run last, after the generic hygiene checks.
RULES = [
    ("present", check_present),
    ("within-limit", check_within_limit),
    ("tidy", check_tidy),
    ("has-letters", check_has_letters),
    ("no-controls", check_no_controls),
    ("final-stop", check_final_stop),
    ("long-enough", check_long_enough),
    ("keywords", check_keywords),
    ("three-step-shrink", check_three_step_shrink),
]


def validate(candidate):
    """Walk the rule table in order; return the first failure, else None."""
    for label, rule in RULES:
        failure = rule(candidate)
        if failure is not None:
            return failure
    return None


def emit(candidate):
    # Make sure the output directory exists, then write the exact
    # bytes of the line -- no trailing newline is added, so the file
    # holds the entry and nothing else.
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_text(candidate, encoding="utf-8")


def main():
    # Validate first, write second. A failing line never reaches
    # the output file, and the failure message goes to stderr with
    # exit code 1 so a caller can tell something went wrong.
    failure = validate(LINE)
    if failure is not None:
        return report_error(failure)
    emit(LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
