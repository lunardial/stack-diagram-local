#!/usr/bin/env python3
"""Build icon packs from the official zip files you downloaded yourself. Offline.

Usage:
  python3 setup_icons.py ZIP [ZIP ...] [--out PACKS_DIR]

Download the zips from each vendor's official icon page (links in the README) and pass them here:
  Azure         Azure_Public_Service_Icons_V*.zip              -> assets/packs/azure.json
  AWS           Icon-package_*.zip                             -> assets/packs/aws.json
  Google Cloud  core-products-icons.zip, category-icons.zip    -> assets/packs/gcp.json

The vendor is recognised from the zip's contents. Only the service/product SVGs are packed,
unchanged; PDFs, slide decks and PNGs in the zips are left out. Running it again for the same
vendor replaces that vendor's pack (pass both Google Cloud zips in one run).

The packs hold the vendors' icons: keep them out of public repositories. Each vendor allows its
icons for architecture diagrams and documentation; check its terms before putting a pack anywhere
else.
"""
import io, json, pathlib, sys, zipfile
from datetime import date

import iconpack


def members(zf, prefix=""):
    """(path, bytes) for every file, descending into zips inside the zip."""
    for info in zf.infolist():
        if info.is_dir():
            continue
        path = prefix + info.filename
        if path.lower().endswith(".zip"):
            try:
                inner = zipfile.ZipFile(io.BytesIO(zf.read(info)))
            except zipfile.BadZipFile:
                continue
            yield from members(inner, path + "/")
        else:
            yield path, zf.read(info) if path.lower().endswith(".svg") else None


def scan(zip_path):
    """{vendor: {name: {"svg": ..., "dark": ...}}} found in one zip."""
    found = {}
    files = {}
    with zipfile.ZipFile(zip_path) as zf:
        for path, data in members(zf):
            if data is not None:
                files[path] = data
    for path in sorted(files):
        for vendor, rx in iconpack.VENDOR_RE.items():
            m = rx.search(path)
            if not m:
                continue
            data = files[path]
            if not iconpack.looks_svg(data):
                continue
            g = m.groupdict()
            if vendor == "aws":
                # the General- prefix keeps General-Shield from taking the short name of AWS-Shield
                name = g["name"] or g["group"] or f"General-{g['general']}"
                dark_path = path.replace("_Light", "_Dark") if g["general"] else path[:-4] + "_Dark.svg"
            else:
                name, dark_path = g["name"].strip(), None
            entry = {"svg": data.decode("utf-8")}
            if dark_path and dark_path in files and iconpack.looks_svg(files[dark_path]):
                entry["dark"] = files[dark_path].decode("utf-8")
            found.setdefault(vendor, {}).setdefault(name, entry)   # first folder wins, as before
    return found


def main():
    args = sys.argv[1:]
    out = iconpack.PACKS_DIR
    if "--out" in args:
        i = args.index("--out"); out = pathlib.Path(args[i + 1]); del args[i:i + 2]
    if not args or any(a.startswith("-") for a in args):
        print(__doc__); sys.exit(1)
    out.mkdir(parents=True, exist_ok=True)

    packs, sources = {}, {}
    for z in map(pathlib.Path, args):
        try:
            found = scan(z)
        except (OSError, zipfile.BadZipFile) as e:
            sys.exit(f"FAIL {z}: not a readable zip ({e})")
        if not found:
            sys.exit(f"FAIL {z}: no Azure, AWS or Google Cloud icons found. Is it the official icon zip?")
        for vendor, icons in found.items():
            packs.setdefault(vendor, {}).update({k: v for k, v in icons.items() if k not in packs.get(vendor, {})})
            sources.setdefault(vendor, []).append(z.name)

    for vendor, icons in packs.items():
        path = out / f"{vendor}.json"
        pack = {"pack": vendor, "title": iconpack.TITLES[vendor], "packages": sources[vendor],
                "built": date.today().isoformat(),
                "note": "Vendor icons, unmodified. For architecture diagrams and documentation only; "
                        "do not publish this file.",
                "icons": dict(sorted(icons.items(), key=lambda kv: kv[0].lower()))}
        path.write_text(json.dumps(pack, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"OK   {vendor:<6} {len(icons):>4} icons  {path.stat().st_size // 1024:>6} KB  -> {path}")


if __name__ == "__main__":
    main()
