"""List partition sources, optionally limiting the result to the first N files."""

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()

    files = sorted(Path("partitions").glob("*.ly"))
    if args.limit is not None:
        files = files[: args.limit]
    for path in files:
        print(path)


if __name__ == "__main__":
    main()
