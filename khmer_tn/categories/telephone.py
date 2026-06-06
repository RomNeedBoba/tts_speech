"""TELEPHONE  (category 13)

Reads a Cambodian phone number digit by digit; "+" is read as បូក.

    012 345 678       -> សូន្យ មួយ ពីរ បី បួន ប្រាំ ប្រាំមួយ ប្រាំពីរ ប្រាំបី
    012-345-678       -> (same)
    0975551234        -> (10 digits, same idea)
    +855 12 345 678   -> បូក ប្រាំបី ប្រាំ ប្រាំ មួយ ពីរ បី បួន ប្រាំ ប្រាំមួយ ...

Detection is validated by length: leading 0 -> 9-10 digits total; +855 / 855
-> a national part of 8-9 digits after the country code. Runs that are too
short or too long are left untouched, so years, IDs and ordinary numbers are
not mistaken for phone numbers. Separators: space or hyphen.
TELEPHONE runs before the CARDINAL catch-all.
"""

import re

from .base import BaseNormalizer
from ..utils.digits import khmer_to_arabic
from ..utils.number_reader import read_int

_SEP = r"[ \u00a0\-]"
_D = "[0-9០-៩]"


class TelephoneNormalizer(BaseNormalizer):
    category = "TELEPHONE"
    pattern = re.compile(
        rf"(?<![0-9០-៩A-Za-z+])\+?(?:855|៨៥៥|[0០])(?:{_SEP}?{_D}){{6,11}}(?![0-9០-៩])"
    )

    def expand(self, match: re.Match) -> str:
        raw = match.group(0)
        digits = "".join(c for c in khmer_to_arabic(raw) if c.isdigit())

        if digits.startswith("855"):
            valid = 8 <= len(digits) - 3 <= 9          # national part after 855
        else:
            valid = 9 <= len(digits) <= 10             # leading-0 form
        if not valid:
            return raw

        spoken = " ".join(read_int(int(c)) for c in digits)
        return ("បូក " + spoken) if "+" in raw else spoken