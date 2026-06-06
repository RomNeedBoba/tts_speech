"""ORDINAL  (category 02)

Khmer forms ordinals with the prefix ទី followed by the cardinal number:

    ទី + <cardinal>      1st -> ទីមួយ,  2nd -> ទីពីរ,  10th -> ទីដប់

This is the standard official/legal pattern, used for ranks, article items,
points, paragraphs, etc. (e.g. ចំណុចទី៣, កថាខណ្ឌទី២, លំដាប់ទី១).

Rule
----
Detect the marker ទី immediately followed by one or more digits (Khmer ០-៩
or Arabic 0-9), optionally separated by a space, and rewrite the digits as
their cardinal words while keeping the ទី prefix:

    ទី១   -> ទីមួយ
    ទី ៥  -> ទីប្រាំ
    ទី21  -> ទីម្ភៃមួយ

The digit requirement disambiguates from ទី used as a noun ("place"),
e.g. ទីក្រុង (city) or ទីតាំង (location) are left untouched.
"""

import re

from .base import BaseNormalizer
from ..utils.digits import to_int
from ..utils.number_reader import read_int

PREFIX = "ទី"


class OrdinalNormalizer(BaseNormalizer):
    category = "ORDINAL"
    # ទី, optional whitespace, then a run of Khmer or Arabic digits.
    pattern = re.compile(r"ទី\s*([០-៩0-9]+)")

    def expand(self, match: re.Match) -> str:
        number = to_int(match.group(1))
        return PREFIX + read_int(number)
