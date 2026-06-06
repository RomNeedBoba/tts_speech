"""TIME  (category 07)

Reads clock times written as H:MM or H:MM:SS, with an optional ម៉ោង prefix.

    ម៉ោង ៣:៣០  -> ម៉ោងបី សាមសិបនាទី
    15:30      -> ម៉ោងដប់ប្រាំ សាមសិបនាទី
    ៩:០៥       -> ម៉ោងប្រាំបួន ប្រាំនាទី
    12:00      -> ម៉ោងដប់ពីរ              (zero minutes dropped)
    10:15:30   -> ម៉ោងដប់ ដប់ប្រាំនាទី សាមសិបវិនាទី

The hour is read literally (24-hour input stays 24-hour). Only valid clocks
are converted (hour 0-23, minute/second 0-59); otherwise the text is left
untouched. The minute must be 2 digits, so ratios like 3:1 are not matched.
TIME must run before the CARDINAL catch-all.
"""

import re

from .base import BaseNormalizer
from ..utils.digits import to_int
from ..utils.number_reader import read_int

HOUR = "ម៉ោង"
MINUTE = "នាទី"
SECOND = "វិនាទី"

_D = "[0-9០-៩]"


class TimeNormalizer(BaseNormalizer):
    category = "TIME"

    def __init__(self):
        self.pattern = re.compile(
            rf"(?:ម៉ោង\s*)?(?<![0-9០-៩])({_D}{{1,2}}):({_D}{{2}})(?::({_D}{{2}}))?(?![0-9០-៩])"
        )

    def expand(self, match: re.Match) -> str:
        h = to_int(match.group(1))
        m = to_int(match.group(2))
        s = to_int(match.group(3)) if match.group(3) else None
        if not (0 <= h <= 23 and 0 <= m <= 59 and (s is None or 0 <= s <= 59)):
            return match.group(0)
        out = HOUR + read_int(h)
        if m:
            out += " " + read_int(m) + MINUTE
        if s:
            out += " " + read_int(s) + SECOND
        return out