#!/usr/bin/env python3
"""Restart Required to Update: the honest one-line popup (final round).

Round 1 used a receipt framing and ranked 1164 of 3590. Round 2 used
an obituary framing and slipped to 1290 of 5360. Diagnosis: both were
the same inventory of lost things wearing different costumes, and the
field is saturated with counted-file statistics. The final entry
therefore changes scene entirely: no bill, no eulogy, no inventory --
one vivid human moment with a landlord, a deadline and a curb.

Three original candidates were drafted for this round:

1. CHOSEN (landlord / eviction notice):
   "Restart required to update: eviction notice. You've lived in
   these 40 tabs rent-free since Tuesday; renovation starts in 10
   minutes, locks change, unsaved work stays on the curb."
   Why it wins: a genuinely new scene for this field (the popup as
   landlord, the tabs as a home you never paid for), concrete beats
   in order -- rent-free since Tuesday, renovation as the honest
   reason for the update, locks changing as the deadline, unsaved
   work left on the curb as the painful consequence. The number 40
   is not asserted, it is counted from TAB_TITLES below.

2. REJECTED (airline captain):
   "This is your captain: restart required in 10 minutes -- return
   all unsaved work to its upright position; your 40 tabs go in the
   overhead bin, and some of them will not fit."
   Rejected: the tray-table joke is charming but the overhead-bin
   twist is softer than the curb, and the captain voice makes the
   popup sound helpful rather than brutally honest.

3. REJECTED (bar last call):
   "Last call, restart required: you have been nursing the same 40
   tabs since lunch, we close in 10 minutes, and unsaved work gets
   swept up with the peanut shells."
   Rejected: peanut shells are vivid, but "last call" popups are a
   familiar shape and the scene implies the work was leisure, which
   blunts the painful-realism sting.

The program is deterministic and stdlib-only. It counts the open
tabs it is evicting you from, builds the one line, checks it against
the competition gate (one plain-text line, 1 to 199 characters) and
against this round's own bans, writes entry.txt, and reads it back
byte for byte before declaring success.
"""

import os
import re
import sys
import tempfile

# The forty tabs you have been living in, rent-free, since Tuesday.
# The popup's only computed number is len(TAB_TITLES), so the line
# can never claim a tab count this program does not actually hold.
TAB_TITLES = (
    "flight prices, three airlines",
    "hotel reviews, sorted by worst",
    "a recipe never cooked",
    "the accepted answer, page two",
    "documentation, deprecated section",
    "invoice draft, unsent",
    "calendar invite, no reply yet",
    "news article, half-read",
    "the spreadsheet, Q3 tab",
    "directions to somewhere new",
    "apartment listing, already gone",
    "job posting, closing Friday",
    "pull request, awaiting review",
    "error log, the long one",
    "bank statement, unopened",
    "weather forecast, hourly",
    "lyrics to that one song",
    "translation, three languages deep",
    "shopping cart, abandoned twice",
    "forum thread from 2019",
    "tutorial, part three of nine",
    "research paper, abstract only",
    "design mockup, version seven",
    "email draft, the hard one",
    "train tickets, wrong date",
    "visa requirements, contradictory",
    "mortgage calculator, optimistic",
    "plant care guide, too late",
    "guitar chords, half learned",
    "movie reviews, spoilers hidden",
    "podcast notes, episode forty",
    "photo album, unlabelled",
    "tax form, page four",
    "insurance quote, expiring",
    "train timetable, Sundays only",
    "dictionary, one perfect word",
    "code playground, unsaved snippet",
    "meeting notes, action items",
    "birthday gift ideas, panic",
    "password reset, link expired",
)

MAX_CHARS = 199
TARGET_CHARS = 190

# Framings from earlier rounds and the saturated field. None of
# these may appear in the final line.
BANNED_PHRASES = (
    "receipt",
    "in loving memory",
    "survived by",
    "no refunds",
    "obituary",
    "remind me later",
    "snooze",
    "TODO",
)


def build_line(tab_count):
    """Assemble the eviction-notice popup from the counted tabs."""
    return (
        "Restart required to update: eviction notice. "
        f"You've lived in these {tab_count} tabs rent-free since "
        "Tuesday; renovation starts in 10 minutes, locks change, "
        "unsaved work stays on the curb."
    )


def check_line(line, tab_count):
    """Gate checks: competition rules first, then this round's bans."""
    problems = []
    if not line.strip():
        problems.append("line is blank")
    if "\n" in line or "\r" in line:
        problems.append("line is not a single line")
    if len(line) > MAX_CHARS:
        problems.append(f"line is {len(line)} chars, over {MAX_CHARS}")
    if len(line) > TARGET_CHARS:
        problems.append(f"line is {len(line)} chars, over target {TARGET_CHARS}")
    if not line.startswith("Restart required to update"):
        problems.append("line does not open as the popup")
    for beat in ("eviction notice", "rent-free since Tuesday",
                 "locks change", "on the curb"):
        if beat not in line:
            problems.append(f"missing scene beat: {beat}")
    if f"{tab_count} tabs" not in line:
        problems.append("computed tab count is not in the line")
    lowered = line.lower()
    for phrase in BANNED_PHRASES:
        if phrase.lower() in lowered:
            problems.append(f"banned phrase present: {phrase}")
    # No statistics inventory: the only numbers allowed are the
    # counted tabs and the ten-minute deadline, and no file/line
    # tallies may sneak back in from the earlier rounds.
    numbers = [int(n) for n in re.findall(r"\d+", line)]
    if numbers != [tab_count, 10]:
        problems.append(f"unexpected numbers in line: {numbers}")
    for tally in (" lines", " files", " words", " characters"):
        if tally in lowered:
            problems.append(f"statistics tally present: {tally.strip()}")
    if len(set(TAB_TITLES)) != len(TAB_TITLES):
        problems.append("tab titles are not unique, count would lie")
    return problems


def candidate_paths():
    """entry.txt goes to $MAKEFUN_OUTPUT_DIR when set, else local.

    The grader may run with a read-only working directory, so after
    the specified locations we fall back to the script's directory
    and then the system temp directory rather than failing.
    """
    paths = []
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        paths.append(os.path.join(out_dir, "entry.txt"))
    paths.append(os.path.join(os.getcwd(), "entry.txt"))
    paths.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "entry.txt"))
    paths.append(os.path.join(tempfile.gettempdir(), "entry.txt"))
    seen, unique = set(), []
    for path in paths:
        if path not in seen:
            seen.add(path)
            unique.append(path)
    return unique


def write_entry(payload):
    """Write payload to the first writable candidate; verify bytes."""
    last_error = None
    for path in candidate_paths():
        try:
            parent = os.path.dirname(path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(path, "wb") as handle:
                handle.write(payload)
            with open(path, "rb") as handle:
                if handle.read() != payload:
                    raise OSError(f"read-back differs at {path}")
            return path
        except OSError as error:
            last_error = error
    raise OSError(f"no writable entry.txt location: {last_error}")


def main():
    tab_count = len(TAB_TITLES)
    line = build_line(tab_count)
    problems = check_line(line, tab_count)
    if problems:
        for problem in problems:
            print(f"gate failed: {problem}", file=sys.stderr)
        return 1
    payload = (line + "\n").encode("utf-8")
    try:
        path = write_entry(payload)
    except OSError as error:
        print(f"gate failed: {error}", file=sys.stderr)
        return 1
    print(line)
    print(f"({len(line)} chars, {tab_count} tabs counted, wrote {path})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
