#!/usr/bin/env python3
"""Emit one warning to the writer six minutes before a leveraged SOL long
he called 'small size' is liquidated by three cents, rebounds without him,
and takes his kid's school fees, due that same morning, down with it."""

import os
import sys
from pathlib import Path

TARGET_BYTES = 124          # entry size; must stay under the 127-byte line it replaces
MAX_BYTES = 126             # hard ceiling for the size tie-break

# Trade facts as numbers, so every clock string and gap in the line is
# derived and checked rather than trusted from hand-typed text.
LEVERAGE = 40
ASSET = "SOL"
ENTRY_CLOCK = (2, 31)       # the long opens
WRECK_CLOCK = (2, 37)       # liquidation lands
REBOUND_CLOCK = (2, 44)     # price is back up without him
MISS_CENTS = 3              # how far past the liquidation line it prints
REBOUND_PCT = 8             # size of the move that happens afterwards
FEES_USD = 460              # the kid's school fees riding on the trade
FEES_DUE = "9 a.m."         # when the fees have to be paid that morning


def clock_text(pair):
    hour, minute = pair
    return f"{hour}:{minute:02d}"


def minutes_between(start, end):
    return (end[0] * 60 + end[1]) - (start[0] * 60 + start[1])


def check_chronology():
    """The warning only makes sense if the morning runs in order: the
    long opens, liquidation lands, the rebound mocks him, and the fees
    deadline still waits at 9 a.m. with nothing left to pay it."""
    stamps = [ENTRY_CLOCK, WRECK_CLOCK, REBOUND_CLOCK]
    totals = [h * 60 + m for h, m in stamps]
    if totals != sorted(totals) or len(set(totals)) != len(totals):
        sys.exit("trade clocks must run strictly forward")
    fees_hour = int(FEES_DUE.split(":")[0].split()[0])
    if fees_hour * 60 <= totals[-1]:
        sys.exit("fees deadline must fall after the rebound")


def compose_warning():
    check_chronology()
    ahead = minutes_between(ENTRY_CLOCK, WRECK_CLOCK)
    rebound_gap = minutes_between(WRECK_CLOCK, REBOUND_CLOCK)
    if ahead != 6:
        sys.exit(f"timeline broken: liquidation gap is {ahead} min, expected 6")
    if rebound_gap != 7:
        sys.exit(f"timeline broken: rebound gap is {rebound_gap} min, expected 7")
    if LEVERAGE <= 1 or MISS_CENTS <= 0 or REBOUND_PCT <= 0 or FEES_USD <= 0:
        sys.exit("trade facts must stay positive")

    opener = f"Me, {ahead} min ahead: "
    lie = f"'small size' is {LEVERAGE}x {ASSET} at {clock_text(ENTRY_CLOCK)}, "
    wreck = f"liq'd {clock_text(WRECK_CLOCK)} by ${MISS_CENTS / 100:.2f}, "
    irony = f"+{REBOUND_PCT}% at {clock_text(REBOUND_CLOCK)}; "
    stake = f"your kid's ${FEES_USD} fees due {FEES_DUE} die too."

    pieces = [opener, lie, wreck, irony, stake]
    for piece in pieces:
        if not piece.strip():
            sys.exit("empty segment while composing the warning")
        if any(ch in piece for ch in "\n\r\t"):
            sys.exit("control character slipped into a segment")
    joined = "".join(pieces)
    ledger = sum(len(piece) for piece in pieces)
    if len(joined) != ledger:
        sys.exit(f"segment ledger mismatch: joined {len(joined)} vs ledger {ledger}")
    return joined


def guard(text):
    if not 1 <= len(text) <= 280:
        sys.exit(f"length {len(text)} falls outside the 1-280 window")
    if text != text.strip() or "  " in text:
        sys.exit("stray whitespace in the composed line")
    if len(text.splitlines()) != 1:
        sys.exit("the entry must stay exactly one line")
    size = len(text.encode("utf-8"))
    if size != len(text):
        sys.exit("entry must stay plain ASCII so byte and char counts agree")
    if size != TARGET_BYTES:
        sys.exit(f"composed {size} bytes, expected {TARGET_BYTES}")
    if size > MAX_BYTES:
        sys.exit("entry must stay under 127 bytes for the tie-break")
    required = (
        "'small size'",
        f"{LEVERAGE}x",
        ASSET,
        clock_text(ENTRY_CLOCK),
        clock_text(WRECK_CLOCK),
        f"${MISS_CENTS / 100:.2f}",
        f"+{REBOUND_PCT}%",
        clock_text(REBOUND_CLOCK),
        f"${FEES_USD}",
        "kid's",
        FEES_DUE,
    )
    missing = [token for token in required if token not in text]
    if missing:
        sys.exit(f"missing load-bearing tokens: {missing}")


def emit(text):
    folder = Path(os.environ.get("OUTPUT_DIR", "/output"))
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "entry.txt").write_text(text + "\n", encoding="utf-8")


def main():
    warning = compose_warning()
    guard(warning)
    emit(warning)


if __name__ == "__main__":
    main()
