"""Command-line entry point for the normalizer.

Usage
-----
    # normalize the text given as arguments
    python -m khmer_tn "ចំណុចទី៣ មាន ៥ ករណី"

    # interactive: type a line, press Enter, get the normalized line
    python -m khmer_tn

    # normalize piped text (one line in -> one line out)
    echo "តម្លៃ ៣.១៤ និង ២៥ ករណី" | python -m khmer_tn
"""

import sys

from . import KhmerNormalizer


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    nm = KhmerNormalizer()

    if argv:                                   # text passed as arguments
        print(nm.normalize(" ".join(argv)))
        return

    if sys.stdin.isatty():                     # interactive prompt
        print("Khmer text normalizer. Type a line and press Enter (Ctrl-C to quit).")
    try:
        for line in sys.stdin:                 # one line in -> one line out
            line = line.rstrip("\n")
            if line:
                print(nm.normalize(line))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()