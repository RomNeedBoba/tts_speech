"""RANGE  (category 05)

Reads a numeric range written with a dash as "<a>ដល់<b>" (a to b).

    ៥-១០     -> ប្រាំដល់ដប់
    1-5      -> មួយដល់ប្រាំ
    100-200  -> មួយរយដល់ពីររយ

Conservative on purpose. Only a tight "<num>-<num>" with genuine cardinal
operands (no leading zeros) and no adjacent dash/dot/digit is matched, so it
does NOT touch phone numbers (012-345-678), ISO dates (2024-01-15), or spaced
expressions (5 - 10). When DATE / TELEPHONE / ID are added they should run
BEFORE RANGE. Dash markers handled: - (hyphen), – (en dash), — (em dash).
"""

import re

from .base import BaseNormalizer
from ..utils.digits import to_int
from ..utils.number_reader import read_int

CONNECTOR = "ដល់"  # "to / until"  (use "ទៅ" for an alternative)

_INT = r"(?:[1-9១-៩][0-9០-៩]*|[0០])"  # cardinal operand, no leading zero


class RangeNormalizer(BaseNormalizer):
    category = "RANGE"

    def __init__(self, connector: str = CONNECTOR):
        self.connector = connector
        self.pattern = re.compile(
            rf"(?<![0-9០-៩.\-\u2013\u2014])({_INT})[-\u2013\u2014]({_INT})"
            rf"(?![0-9០-៩.\-\u2013\u2014])"
        )

    def expand(self, match: re.Match) -> str:
        a = read_int(to_int(match.group(1)))
        b = read_int(to_int(match.group(2)))
        return a + self.connector + b