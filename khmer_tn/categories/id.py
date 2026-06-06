"""ID  (category 15)

Spells out identifier / reference codes character by character. A token that
contains at least one Latin letter AND one digit is treated as a code: Latin
letters are mapped to their Khmer letter-names (so the acoustic model gets a
pronounceable token), digits are read as Khmer digit words, and separators
(- _ etc.) are dropped.

    KH1234        -> ខេ អេច មួយ ពីរ បី បួន
    A-205         -> អេ ពីរ សូន្យ ប្រាំ
    2AB3          -> ពីរ អេ ប៊ី បី
"""

import re

from .base import BaseNormalizer
from ..utils.letter_names import letter_name
from ..utils.number_reader import read_int


def _is_latin_alpha(c: str) -> bool:
    return c.isascii() and c.isalpha()


class IdNormalizer(BaseNormalizer):
    category = "ID"
    pattern = re.compile(
        r"(?<![A-Za-z0-9០-៩])[A-Za-z0-9០-៩][A-Za-z0-9០-៩_\-]*(?![A-Za-z0-9០-៩])"
    )

    def expand(self, match: re.Match) -> str:
        s = match.group(0)
        has_letter = any(_is_latin_alpha(c) for c in s)
        has_digit = any(c.isdigit() for c in s)
        if not (has_letter and has_digit):
            return s

        out = []
        for c in s:
            if _is_latin_alpha(c):
                out.append(letter_name(c))
            elif c.isdigit():
                out.append(read_int(int(c)))
            # separators (- _ etc.) are skipped
        return " ".join(out)    