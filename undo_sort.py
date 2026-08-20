from __future__ import annotations

import csv
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "sorted-projects" / "sorting-manifest.csv"


def main() -> int:
    if not MANIFEST.is_file():
        print(f"Manifest not found: {MANIFEST}")
        return 1

    moved = 0
    skipped = 0
    failed = 0

    with MANIFEST.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    print(f"Found {len(rows)} repositories in manifest.\n")

    for row in rows:
        source = Path(row["source"])
        target = Path(row["target"])

        if not target.exists():
            print(f"SKIP    {row['repository']} - target missing")
            skipped += 1
            continue

        if source.exists():
            print(f"SKIP    {row['repository']} - original location already exists")
            skipped += 1
            continue

        try:
            source.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(target), str(source))

            print(f"RESTORE {row['repository']}")
            moved += 1

        except Exception as error:
            print(f"FAILED  {row['repository']} - {error}")
            failed += 1

    print("\n" + "=" * 50)
    print(f"Restored : {moved}")
    print(f"Skipped  : {skipped}")
    print(f"Failed   : {failed}")
    print("=" * 50)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())