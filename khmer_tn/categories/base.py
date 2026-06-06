"""Base class every category normalizer inherits from.

The contract is small on purpose:
  * `category`  - the tag name (e.g. "ORDINAL")
  * `pattern`   - a compiled regex that detects spans to expand (or None)
  * `expand()`  - turn one regex Match into its spoken form

`normalize()` then does a safe regex substitution over the whole string. If an
`expand()` raises, the original matched text is left untouched rather than
crashing the pipeline.
"""

import re
from abc import ABC, abstractmethod


class BaseNormalizer(ABC):
    category: str = "BASE"
    pattern: "re.Pattern | None" = None

    @abstractmethod
    def expand(self, match: re.Match) -> str:
        """Return the spoken form for a single match."""
        raise NotImplementedError

    def normalize(self, text: str) -> str:
        if self.pattern is None:
            return text
        return self.pattern.sub(self._expand_safe, text)

    def _expand_safe(self, match: re.Match) -> str:
        try:
            return self.expand(match)
        except Exception:
            return match.group(0)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<{self.__class__.__name__} category={self.category!r}>"