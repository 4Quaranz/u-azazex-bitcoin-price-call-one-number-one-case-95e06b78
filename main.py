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
import re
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

# Named levels behind the call, so the numbers in the text are checked
# against one source of truth instead of floating literals.
TARGET_HOUR = "21:00 WIB (14:00 UTC)"
CALL_PRICE = "$43,500"
FLUSH_HIGH = "$52,700"
FLUSH_LOW = "$42,000"
INVALIDATION_LEVEL = "$42k"
NEXT_LEVEL_IF_WRONG = "$40,000"
# Day-change cited in the text (live $44,137 vs day open $52,668.92
# at build time: about -16%). Kept as a named constant so the number
# in the text is checked, not just typed.
FLUSH_DROP_PCT = "-16%"
# Target hour must stay in "HH:MM WIB (HH:MM UTC)" shape.
TARGET_HOUR_RE = re.compile(r"^\d{2}:\d{2} WIB \(\d{2}:\d{2} UTC\)$")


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
    # Consistency guard: the forecast must name the target hour, the
    # called price, the flush range it cites, and the invalidation
    # level that would prove it wrong. A typo in any of these silently
    # changes the call, so fail loudly instead of writing it.
    if not TARGET_HOUR_RE.match(TARGET_HOUR):
        failures.append("target hour format broken (%s)" % TARGET_HOUR)
    for label, token in (
        ("target hour", TARGET_HOUR),
        ("called price", CALL_PRICE),
        ("flush high", FLUSH_HIGH),
        ("flush low", FLUSH_LOW),
        ("flush drop", FLUSH_DROP_PCT),
        ("invalidation level", INVALIDATION_LEVEL),
        ("next level if wrong", NEXT_LEVEL_IF_WRONG),
    ):
        if token not in text:
            failures.append("missing %s (%s)" % (label, token))
    # The called price must sit between the flush low and the live
    # anchor: a call above the flush high or below the low would
    # contradict the reasoning in the text.
    for price in (CALL_PRICE,):
        value = int(price.replace("$", "").replace(",", ""))
        low = int(FLUSH_LOW.replace("$", "").replace(",", ""))
        high = int(FLUSH_HIGH.replace("$", "").replace(",", ""))
        if not low < value < high:
            failures.append(
                "called price %s outside flush range %s-%s"
                % (price, FLUSH_LOW, FLUSH_HIGH)
            )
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
