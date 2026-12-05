#!/usr/bin/env python3
"""Write one warning line to a past self, minutes before a doomed leveraged long."""

import os
import sys
from pathlib import Path

EXPECTED_LEN = 131


def build_line() -> str:
    open_hour = 2
    open_minute = 47
    liquidation_hour = 2
    liquidation_minute = 58
    minutes_ahead = liquidation_minute - open_minute
    leverage = 20
    rent_dollars = 812

    greeting = "Hey, it's you in "
    setup = ": that "
    trade_kind = " long you open at "
    fate = " gets liquidated at "
    consequence = ", and the $"
    closing = " rent money never comes back."

    open_time = f"{open_hour}:{open_minute:02d} a.m."
    liquidation_time = f"{liquidation_hour}:{liquidation_minute:02d}"

    if minutes_ahead != 11:
        sys.exit("validation failed: liquidation gap is not the recorded 11 minutes")
    if liquidation_hour != open_hour:
        sys.exit("validation failed: liquidation must land in the same hour")
    if rent_dollars <= 0 or leverage <= 1:
        sys.exit("validation failed: rent and leverage figures must stay positive")

    check_segment("greeting", greeting, 17)
    check_segment("setup", setup, 7)
    check_segment("trade_kind", trade_kind, 18)
    check_segment("fate", fate, 20)
    check_segment("consequence", consequence, 11)
    check_segment("closing", closing, 29)
    check_segment("open_time", open_time, 9)
    check_segment("liquidation_time", liquidation_time, 4)

    line = (
        greeting
        + f"{minutes_ahead} minutes"
        + setup
        + f"{leverage}x"
        + trade_kind
        + open_time
        + fate
        + liquidation_time
        + consequence
        + f"{rent_dollars:,}"
        + closing
    )
    return line


def check_segment(name: str, segment: str, expected_len: int) -> None:
    if len(segment) != expected_len:
        sys.exit(
            f"validation failed: segment {name!r} has length {len(segment)}, "
            f"expected {expected_len}"
        )
    if segment != segment.strip() and name not in {"greeting", "setup", "trade_kind", "fate", "consequence", "closing"}:
        sys.exit(f"validation failed: segment {name!r} has stray outer whitespace")
    if "\n" in segment or "\r" in segment or "\t" in segment:
        sys.exit(f"validation failed: segment {name!r} contains a control character")


def validate(line: str) -> None:
    if not (1 <= len(line) <= 280):
        sys.exit(f"validation failed: line length {len(line)} is outside 1-280")
    if len(line) + 1 > 280:
        sys.exit("validation failed: line plus closing newline would exceed 280")
    if not line.strip():
        sys.exit("validation failed: line is only whitespace")
    if line != line.strip():
        sys.exit("validation failed: line has leading or trailing whitespace")
    if "  " in line:
        sys.exit("validation failed: line contains a double space")
    if "\n" in line or "\r" in line:
        sys.exit("validation failed: line contains a newline")
    if len(line.splitlines()) != 1:
        sys.exit("validation failed: line is not exactly one line")
    if len(line) != EXPECTED_LEN:
        sys.exit(
            f"validation failed: line length {len(line)} != expected {EXPECTED_LEN}"
        )
    # The warning must still name its three hard facts: the leverage,
    # the liquidation minute, and the rent amount at stake.
    for token in ("20x", "2:58", "$812"):
        if token not in line:
            sys.exit(f"validation failed: line is missing required token {token!r}")


def main() -> None:
    line = build_line()
    validate(line)
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "entry.txt").write_text(line + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
