"""Fail if the public-gallery upload has come back (e.g. after merging upstream).

Run before committing a merge from upstream:  python tools/check_no_share.py
"""
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent
skill = root / "skills" / "stack-diagram"
problems = []

if (skill / "scripts" / "share.py").exists():
    problems.append("skills/stack-diagram/scripts/share.py exists")
if (root / "site").exists():
    problems.append("site/ (gallery source) exists")

pattern = re.compile(r"stacks\.caru\.moe|share\.py|/api/stacks|Share to the gallery", re.I)
for path in skill.rglob("*"):
    if path.is_file() and path.suffix in {".md", ".py", ".html", ".js", ".ts", ".json"}:
        text = path.read_text(encoding="utf-8", errors="ignore")
        for m in pattern.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            problems.append(f"{path.relative_to(root)}:{line}: {m.group(0)}")

# READMEs: the gallery section (translations come from upstream with it).
# README.md names share.py in its fork note, so only the gallery URL and the
# link to site/ count here.
doc_pattern = re.compile(r"stacks\.caru\.moe|\]\((?:\.\./)?site/?\)", re.I)
for path in [root / "README.md", *sorted((root / "docs").glob("*.md"))]:
    if path.is_file():
        text = path.read_text(encoding="utf-8", errors="ignore")
        for m in doc_pattern.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            problems.append(f"{path.relative_to(root)}:{line}: {m.group(0)}")

if problems:
    print("Gallery upload found again:")
    print("\n".join("  " + p for p in problems))
    sys.exit(1)
print("OK: no gallery upload in this copy")
