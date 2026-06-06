"""DECIMAL  (category 03)

Reads decimal numbers. Integer part -> cardinal words; the separator -> a
spoken "point" word (default ក្បៀស, the Khmer term for the comma/decimal mark);
fractional part -> read DIGIT BY DIGIT (so leading zeros are kept).

    ៣.១៤    -> បីក្បៀសមួយបួន
    ០.៥     -> សូន្យក្បៀសប្រាំ
    ១២.០៥   -> ដប់ពីរក្បៀសសូន្យប្រាំ
    1,234.56 -> មួយពាន់ពីររយសាមសិបបួនក្បៀសប្រាំប្រាំមួយ

Conventions (configurable)
--------------------------
By default the WRITTEN decimal separator is "." and the thousands grouping
mark is ",", matching CARDINAL. For the French / older-Khmer convention
(comma = decimal, period = thousands) construct it as::

    DecimalNormalizer(decimal_sep=",", thousands_sep=".")

DECIMAL must run BEFORE CARDINAL in the pipeline so it claims "3.14" before
CARDINAL would read the bare digits.
"""

import re

from .base import BaseNormalizer
from ..utils.digits import to_int
from ..utils.number_reader import read_int, read_digits

_D = "[0-9០-៩]"  # one Khmer or Arabic digit


class DecimalNormalizer(BaseNormalizer):
    category = "DECIMAL"

    def __init__(self, decimal_sep=".", thousands_sep=",", point_word="ក្បៀស"):
        self.decimal_sep = decimal_sep
        self.thousands_sep = thousands_sep
        self.point_word = point_word

        sep = re.escape(decimal_sep)
        if thousands_sep and thousands_sep != decimal_sep:
            t = re.escape(thousands_sep)
            int_part = rf"{_D}{{1,3}}(?:{t}{_D}{{3}})+|{_D}+|"  # grouped | plain | empty
        else:
            int_part = rf"{_D}+|"                               # plain | empty

        self.pattern = re.compile(
            rf"(?<![0-9០-៩])({int_part}){sep}({_D}+)(?![0-9០-៩])"
        )

    def expand(self, match: re.Match) -> str:
        int_raw = match.group(1)
        if self.thousands_sep:
            int_raw = int_raw.replace(self.thousands_sep, "")
        n = to_int(int_raw) if int_raw else 0
        return read_int(n) + self.point_word + read_digits(match.group(2))
