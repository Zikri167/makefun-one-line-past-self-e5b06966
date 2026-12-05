#!/usr/bin/env python3
"""Emit a single warning addressed to the writer six minutes before a
leveraged SOL long is liquidated by three cents, then watches the rebound
it paid for happen without it."""

import os
import sys
from pathlib import Path

TARGET_CHARS = 127

# Trade facts, kept as numbers so the timeline arithmetic can be checked
# instead of trusting hand-typed clock strings.
LEVERAGE = 40
ASSET = "SOL"
ENTRY_CLOCK = (2, 31)       # hour, minute the long gets opened
WRECK_CLOCK = (2, 37)       # hour, minute liquidation lands
REBOUND_CLOCK = (2, 44)     # hour, minute price is back up
MISS_CENTS = 3              # how far past the liquidation line it prints
REBOUND_PCT = 8             # size of the move that happens afterwards


def clock_text(pair):
    hour, minute = pair
    return f"{hour}:{minute:02d}"


def minutes_between(start, end):
    return (end[0] * 60 + end[1]) - (start[0] * 60 + start[1])


def compose_warning():
    ahead = minutes_between(ENTRY_CLOCK, WRECK_CLOCK)
    rebound_gap = minutes_between(WRECK_CLOCK, REBOUND_CLOCK)
    if ahead != 6:
        sys.exit(f"timeline broken: liquidation gap is {ahead} min, expected 6")
    if rebound_gap != 7:
        sys.exit(f"timeline broken: rebound gap is {rebound_gap} min, expected 7")
    if LEVERAGE <= 1 or MISS_CENTS <= 0 or REBOUND_PCT <= 0:
        sys.exit("trade facts must stay positive")

    opener = f"Me, {ahead} min ahead: "
    order = f"don't open {LEVERAGE}x {ASSET} long at {clock_text(ENTRY_CLOCK)}, "
    wreck = f"liq'd {clock_text(WRECK_CLOCK)} by ${MISS_CENTS / 100:.2f}, "
    irony = f"+{REBOUND_PCT}% at {clock_text(REBOUND_CLOCK)}; "
    stake = "school fees vanish, "
    jab = "your edge was insomnia."

    pieces = [opener, order, wreck, irony, stake, jab]
    for piece in pieces:
        if not piece or piece != piece.strip() and piece.strip() == "":
            sys.exit("empty segment while composing the warning")
        if "\n" in piece or "\r" in piece or "\t" in piece:
            sys.exit("control character slipped into a segment")
    # Ledger check: the joined text must account for every segment byte,
    # so a silently dropped or duplicated piece cannot slip through.
    ledger = sum(len(piece) for piece in pieces)
    joined = "".join(pieces)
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
    if len(text) != TARGET_CHARS:
        sys.exit(f"composed {len(text)} chars, expected {TARGET_CHARS}")
    # Derive the load-bearing tokens from the trade facts above rather
    # than restating them, so facts and guard can never drift apart.
    required = (
        f"{LEVERAGE}x",
        ASSET,
        clock_text(ENTRY_CLOCK),
        clock_text(WRECK_CLOCK),
        f"${MISS_CENTS / 100:.2f}",
        f"+{REBOUND_PCT}%",
        clock_text(REBOUND_CLOCK),
        "school fees",
        "insomnia",
    )
    missing = [token for token in required if token not in text]
    if missing:
        sys.exit(f"missing load-bearing tokens: {missing}")
    # Tie-breaks compare byte length, so the entry must also stay under
    # the 131-byte line it is trying to displace.
    if len(text.encode("utf-8")) >= 131:
        sys.exit("entry must stay under 131 bytes for the tie-break")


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
