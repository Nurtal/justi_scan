"""Relance tout depuis data/raw/, sans réseau. Usage : python -m src.pipeline"""

import sys

from src import analyze, collect, comparer_infostat, harmonize, inferer, inventory, perimetre, validate
from src.extract import __main__ as extract


def main() -> int:
    sys.argv = ["src.collect", "--hors-ligne"]
    for etape in (collect, inventory, perimetre, comparer_infostat, extract, harmonize, validate,
                  analyze, inferer):
        print(f"\n== {etape.__name__}")
        if code := etape.main():
            return code
    return 0


if __name__ == "__main__":
    sys.exit(main())
