#!/usr/bin/env python3
"""Fail if the repository stops being safe to publish or the skill stops being fully local.

Checks:
  1. No vendor icons are tracked: no Azure/AWS/Google Cloud pack, no .svg/.woff2/.zip in the skill.
  2. Bundled packs are only the freely licensed ones (generic, lucide).
  3. The skill's scripts never use the network (no network modules, no URL fetching), and the
     draw.io exporter writes no URL into its files.
  4. The template and references load nothing from the network.
  5. No gallery or upload code (share.py, site/, the gallery URL).
  6. SKILL.md stays under 20,000 characters.

Run before every commit:  python3 tools/check_local.py
Uses `git ls-files` when in a git checkout, so ignored local packs don't count; otherwise every file.
"""
import json, pathlib, re, subprocess, sys

root = pathlib.Path(__file__).resolve().parent.parent
skill = root / "skills" / "stack-diagram"
problems = []


def tracked():
    try:
        out = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True).stdout
        return [root / p for p in out.decode().split("\0") if p]
    except (OSError, subprocess.CalledProcessError):
        return [p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts]


files = tracked()
rel = lambda p: p.relative_to(root).as_posix()

# 1-2. vendor icons and bundled packs
BUNDLED = {"generic.json", "lucide.json", "LICENSE-lucide.txt"}
for p in files:
    r = rel(p)
    if r.startswith("skills/stack-diagram/assets/packs/") and p.name not in BUNDLED:
        problems.append(f"{r}: only generic.json and lucide.json may be committed (vendor packs stay local)")
    if r.startswith("skills/") and p.suffix.lower() in {".svg", ".woff2", ".woff", ".zip", ".png", ".jpg"}:
        problems.append(f"{r}: no {p.suffix} files in the skill (icons and fonts live in JSON; vendor icons stay local)")
    if p.suffix.lower() == ".zip":
        problems.append(f"{r}: zip files are never committed")
for name in ("generic", "lucide"):
    p = skill / "assets" / "packs" / f"{name}.json"
    if p.exists() and json.loads(p.read_text(encoding="utf-8")).get("pack") != name:
        problems.append(f"{rel(p)}: its \"pack\" field must be {name!r}")

# 3. no network in the skill's scripts
NET_IMPORT = re.compile(r"^\s*(?:import|from)\s+(urllib|http|socket|ssl|requests|httpx|aiohttp|ftplib|smtplib|"
                        r"telnetlib|xmlrpc|websocket|websockets|paramiko|pycurl)\b", re.M)
NET_CALL = re.compile(r"\b(curl|wget|urlopen|page\.goto\(\s*['\"]https?:)", re.I)
for p in sorted((skill / "scripts").glob("*.py")):
    text = p.read_text(encoding="utf-8")
    for m in NET_IMPORT.finditer(text):
        problems.append(f"{rel(p)}:{text.count(chr(10), 0, m.start()) + 1}: imports {m.group(1)} (no network code)")
    for m in NET_CALL.finditer(text):
        problems.append(f"{rel(p)}:{text.count(chr(10), 0, m.start()) + 1}: {m.group(0)} (no network code)")

# 3b. a .drawio file loads what it links to when it is opened, so the exporter may not contain any URL
p = skill / "scripts" / "to_drawio.py"
if p.exists():
    text = p.read_text(encoding="utf-8")
    for m in re.finditer(r"https?://[^\s\"')]*", text):
        problems.append(f"{rel(p)}:{text.count(chr(10), 0, m.start()) + 1}: {m.group(0)} (embed it, a .drawio file must load nothing)")

# 4. nothing in the template loads from the network (xmlns declarations are names, not fetches)
URL = re.compile(r"(?:https?:)?//[A-Za-z0-9.-]+\.[A-Za-z]{2,}[^\s\"'<>)]*")
for p in [skill / "assets" / "template.html"]:
    text = p.read_text(encoding="utf-8")
    for m in URL.finditer(text):
        if "www.w3.org/" in m.group(0):
            continue
        problems.append(f"{rel(p)}:{text.count(chr(10), 0, m.start()) + 1}: {m.group(0)} (the template must load nothing)")

# 5. gallery / upload
if (skill / "scripts" / "share.py").exists():
    problems.append("skills/stack-diagram/scripts/share.py exists")
if any(rel(p).startswith("site/") for p in files):
    problems.append("site/ (gallery source) exists")
GALLERY = re.compile(r"stacks\.caru\.moe|share\.py|/api/stacks|Share to the gallery", re.I)
for p in files:
    if p.suffix in {".md", ".py", ".html", ".json", ".yml", ".yaml"} and p.name != "check_local.py":
        text = p.read_text(encoding="utf-8", errors="ignore")
        for m in GALLERY.finditer(text):
            problems.append(f"{rel(p)}:{text.count(chr(10), 0, m.start()) + 1}: {m.group(0)} (no gallery or upload)")

# 6. SKILL.md size
n = len((skill / "SKILL.md").read_text(encoding="utf-8"))
if n >= 20000:
    problems.append(f"skills/stack-diagram/SKILL.md: {n} characters (keep it under 20,000)")

if problems:
    print("Not safe to publish / not fully local:")
    print("\n".join("  " + p for p in problems))
    sys.exit(1)
print(f"OK: no vendor icons, no network code, no gallery; SKILL.md {n} characters")
