"""YEAR  (category 09)

Khmer reads a year as a plain cardinal (ឆ្នាំ២០២៤ -> ឆ្នាំពីរពាន់ម្ភៃបួន, already
handled by CARDINAL). YEAR's job is to expand the era abbreviations; the
adjacent year number is then read by CARDINAL.

    គ.ស.       -> គ្រិស្តសករាជ        (Christian / Common Era)
    ព.ស.       -> ពុទ្ធសករាជ          (Buddhist Era)

    ព.ស. ២៥៦៨  -> ពុទ្ធសករាជ ពីរពាន់ប្រាំរយហុកសិបប្រាំបី
    គ.ស.២០២៤   -> គ្រិស្តសករាជពីរពាន់ម្ភៃបួន
    ឆ្នាំ ២០២៤ គ.ស. -> ឆ្នាំ ពីរពាន់ម្ភៃបួន គ្រិស្តសករាជ

Variants with/without spaces or a trailing dot are accepted (គ.ស / គ . ស .).
The marker works whether it sits before or after the number. YEAR must run
right after DATE and BEFORE DECIMAL, so the era dots are gone before DECIMAL
could read ".២០២៤" as a decimal.
"""

import re

from .base import BaseNormalizer

ERAS = {
    "ព": "ពុទ្ធសករាជ",    # Buddhist Era
    "គ": "គ្រិស្តសករាជ",  # Christian / Common Era
}


class YearNormalizer(BaseNormalizer):
    category = "YEAR"
    # <ព|គ> . ស [.]   with optional spaces around the dots
    pattern = re.compile(r"([ពគ])\s*\.\s*ស\s*\.?")

    def expand(self, match: re.Match) -> str:
        return ERAS[match.group(1)]