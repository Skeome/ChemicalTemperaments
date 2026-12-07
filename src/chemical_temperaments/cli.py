"""Command-line entry point: ``python -m chemical_temperaments.build ...``.

Kept as a thin wrapper so ``build.py`` holds the logic and this file
holds only the ``__main__`` dispatch.
"""

from .build import main

if __name__ == "__main__":
    raise SystemExit(main())
