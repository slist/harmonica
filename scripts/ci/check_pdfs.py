"""Validate that generated PDF files are readable and non-empty."""

import sys
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError


def main() -> int:
    files = sorted(Path("output").rglob("*.pdf"))
    failed = False
    for path in files:
        try:
            reader = PdfReader(path)
            if not reader.pages:
                raise ValueError("PDF has no pages")
        except (OSError, PdfReadError, ValueError) as error:
            failed = True
            print(f"{path}: {error}")

    print(f"Validated {len(files)} PDF files")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
