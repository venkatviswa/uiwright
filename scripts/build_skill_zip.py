"""Package skill/figma-lite as an uploadable zip (SKL-01).

Usage: uv run python scripts/build_skill_zip.py [--out dist/figma-lite-skill.zip]
The zip holds one top-level folder, figma-lite/, with SKILL.md and its references.
"""

import argparse
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skill" / "figma-lite"
FIXED_TIME = (2026, 1, 1, 0, 0, 0)  # same bytes on every build


def build(out: Path) -> list[str]:
    """Write the zip and return the names inside it."""
    if not (SKILL / "SKILL.md").is_file():
        raise SystemExit(f"no SKILL.md in {SKILL}")
    out.parent.mkdir(parents=True, exist_ok=True)
    names: list[str] = []
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(p for p in SKILL.rglob("*") if p.is_file()):
            name = f"figma-lite/{path.relative_to(SKILL).as_posix()}"
            info = zipfile.ZipInfo(name, FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes())
            names.append(name)
    return names


def main() -> int:
    parser = argparse.ArgumentParser(description="Package the Figma Lite skill as a zip.")
    parser.add_argument("--out", type=Path, default=REPO / "dist" / "figma-lite-skill.zip")
    args = parser.parse_args()
    names = build(args.out)
    print(f"Wrote {args.out} with {len(names)} files: {', '.join(names)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
