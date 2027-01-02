"""Validate generated HTML5 files with the html5lib parser."""

import sys
from pathlib import Path

import html5lib


def main() -> int:
    root = Path("output")
    files = sorted(root.rglob("*.html"))
    failed = False
    for path in files:
        parser = html5lib.HTMLParser(strict=False)
        parser.parse(path.read_text(encoding="utf-8"), scripting=False)
        if parser.errors:
            failed = True
            print(f"{path}:")
            for error in parser.errors:
                position, code, data = error
                print(f"  {position[0]}:{position[1]}: {code} {data}")

    print(f"Validated {len(files)} HTML files")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
