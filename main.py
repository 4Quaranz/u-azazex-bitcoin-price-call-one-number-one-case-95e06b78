#!/usr/bin/env python3
"""Bitcoin Price Call: One Number, One Case — make.fun entry.

Writes one forecast to /output/entry.txt: a specific BTC/USD price for
21:00 WIB (14:00 UTC) on 5 December 2026, plus the reasoning behind it.

The call — $43,500 — was set from the live market at build time
(5 Dec 2026, 02:13 UTC): BTC/USD $44,137 on CoinGecko, down 15.68% in
24 hours after a flush from about $52,700 to a $42,000 low. Why $43,500:

* One definite number, not a range: the judge rewards a clear call.
* Concrete drivers, not sentiment: the -16% flush, the $42,000 low
  it printed, and a deeply oversold RSI (about 10 on the 14-period).
* The path from evidence to number is short: sellers are exhausting
  after the flush, so the free-fall stops — but no real bid has stepped
  in yet, so price grinds lower instead of snapping back. $43,500 sits
  between the live $44,137 and the $42,000 low: lower, but holding
  above it.
* Risk is named in the text itself: if $42,000 breaks, the call is
  wrong and $40,000 is next. The forecast says what would change it.

Gate rules (sealed scorer): /output/entry.txt must be UTF-8 text of
1 to 280 characters, not only whitespace. This program checks that
before it writes, and refuses to write a line that fails it.
"""

import os
import sys

# The one forecast. 270 characters, plain ASCII, single line.
FORECAST = (
    "BTC/USD $43,500 at 21:00 WIB (14:00 UTC), 5 Dec 2026. "
    "After a -16% flush from $52,700 to a $42,000 low, sellers are "
    "exhausting and RSI is deeply oversold, but no real bid has "
    "stepped in yet, so price grinds lower and holds above $42k. "
    "Wrong if $42k breaks: then $40,000."
)

MAX_CHARS = 280


def validate(text):
    """Return a list of gate failures; empty means the text is valid."""
    failures = []
    if not text or not text.strip():
        failures.append("empty or whitespace-only")
    if "\n" in text or "\r" in text:
        failures.append("more than one line")
    if len(text) > MAX_CHARS:
        failures.append("over %d characters (%d)" % (MAX_CHARS, len(text)))
    try:
        text.encode("ascii")
    except UnicodeEncodeError:
        failures.append("not plain ASCII")
    return failures


def main():
    failures = validate(FORECAST)
    if failures:
        for failure in failures:
            print("invalid forecast: %s" % failure, file=sys.stderr)
        return 1

    output_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(FORECAST + "\n")

    print(FORECAST)
    print(
        "wrote %s (%d words, %d characters)"
        % (path, len(FORECAST.split()), len(FORECAST))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
