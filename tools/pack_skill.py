#!/usr/bin/env python3
"""Package the skill, with the vendor packs you built, as one self-contained zip. Offline.

Usage:
  python3 tools/pack_skill.py [--out dist/stack-diagram-skill.zip] [--top-folder]

The zip has SKILL.md at its root (what Microsoft 365 Copilot's Agent Builder expects);
--top-folder puts everything under stack-diagram/ instead (what the Claude apps expect).

It checks the package against the limits agent skill hosts commonly apply, Microsoft 365
Copilot's among them, and refuses to write a zip that breaks one:
  - file types: .md .txt .json .html .py only (no .svg, .woff2, images)
  - at most 350 files and 3 folder levels
  - at most 25 MB per file and 50 MB for the whole zip
  - SKILL.md under 20,000 characters

The zip contains the vendor icons in assets/packs/. Keep it inside your organization and
never publish it.
"""
import io, json, pathlib, sys, zipfile

root = pathlib.Path(__file__).resolve().parent.parent
skill = root / "skills" / "stack-diagram"

ALLOWED = {".md", ".txt", ".json", ".html", ".py"}
MAX_FILES, MAX_DEPTH = 350, 3
MAX_FILE, MAX_ZIP = 25 * 1024 * 1024, 50 * 1024 * 1024
MAX_SKILL_MD = 20000
SKIP_DIRS = {"__pycache__", ".ruff_cache"}


def main():
    args = sys.argv[1:]
    out = root / "dist" / "stack-diagram-skill.zip"
    top = ""
    if "--out" in args:
        i = args.index("--out"); out = pathlib.Path(args[i + 1]); del args[i:i + 2]
    if "--top-folder" in args:
        args.remove("--top-folder"); top = "stack-diagram/"
    if args:
        print(__doc__); sys.exit(1)

    problems, files = [], []
    for p in sorted(skill.rglob("*")):
        if not p.is_file() or SKIP_DIRS & set(p.parts):
            continue
        rel = p.relative_to(skill)
        arc = rel.as_posix() + (".txt" if rel.name == "LICENSE" else "")   # hosts want an extension
        files.append((p, top + arc))
        if pathlib.Path(arc).suffix.lower() not in ALLOWED:
            problems.append(f"{rel}: {p.suffix or 'no extension'} is not an allowed file type")
        if len(rel.parts) - 1 + bool(top) > MAX_DEPTH:
            problems.append(f"{rel}: deeper than {MAX_DEPTH} folder levels")
        if p.stat().st_size > MAX_FILE:
            problems.append(f"{rel}: {p.stat().st_size / 1e6:.1f} MB, over 25 MB")
    if len(files) > MAX_FILES:
        problems.append(f"{len(files)} files, over {MAX_FILES}")
    n = len((skill / "SKILL.md").read_text(encoding="utf-8"))
    if n >= MAX_SKILL_MD:
        problems.append(f"SKILL.md: {n} characters, keep it under {MAX_SKILL_MD}")

    packs = []
    for name in ("azure", "aws", "gcp"):
        p = skill / "assets" / "packs" / f"{name}.json"
        if p.exists():
            meta = json.loads(p.read_text(encoding="utf-8"))
            packs.append(f"{name} ({len(meta['icons'])} icons, built {meta.get('built', '?')} "
                         f"from {', '.join(meta.get('packages', []))})")

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p, arc in files:
            z.write(p, arc)
    if buf.tell() > MAX_ZIP:
        problems.append(f"zip is {buf.tell() / 1e6:.1f} MB, over 50 MB")

    if problems:
        print("Not packaged:")
        print("\n".join("  " + x for x in problems))
        sys.exit(1)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(buf.getvalue())
    print(f"OK   {out}  {buf.tell() / 1e6:.1f} MB, {len(files)} files, SKILL.md {n} characters")
    print("     vendor packs: " + ("; ".join(packs) if packs else
          "none. Build them with scripts/setup_icons.py first, or diagrams will use pictograms only."))
    if packs:
        print("     This zip contains vendor icons: keep it inside your organization, never publish it.")


if __name__ == "__main__":
    main()
