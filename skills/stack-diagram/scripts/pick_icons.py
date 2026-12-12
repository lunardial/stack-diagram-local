#!/usr/bin/env python3
"""Copy icons out of the installed packs into a diagram's icons dir. Offline: never uses the network.

Usage:
  python3 pick_icons.py OUTDIR spec [spec ...]

Spec forms:
  name:azure/Service   Azure icon        (e.g. vault:azure/key-vault, app:azure/app-service)
  name:aws/Service     AWS icon          (e.g. fn:aws/AWS-Lambda, s3:aws/s3)
  name:gcp/Product     Google Cloud icon (e.g. run:gcp/Cloud-Run, bq:gcp/BigQuery)
  name:generic/glyph   bundled glyph     (user, browser, device, internet, server)
  name:lucide/icon     bundled Lucide icon (see assets/packs/lucide.json for the names)
  name                 a bundled generic or Lucide name (e.g. user, database)
  name=PATH            a local .svg/.png/.webp file you provide (no URLs)
  azure | aws          the vendor mark, for a group label

Writes OUTDIR/<name>.svg (+ <name>_dark.svg when the vendor has a dark variant) and
OUTDIR/manifest.json, then build.py inlines them. A miss lists every name the pack has,
because a partial match could put the wrong service's icon in a diagram.
"""
import json, pathlib, re, sys

import iconpack

NAME_RE = re.compile(r"[A-Za-z0-9_-]+")   # becomes a filename and an %%ICON_<name>%% token
LOCAL_EXT = {".svg", ".png", ".webp", ".jpg", ".jpeg"}


def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    outdir = pathlib.Path(sys.argv[1]); outdir.mkdir(parents=True, exist_ok=True)
    mpath = outdir / "manifest.json"
    manifest = json.loads(mpath.read_text()) if mpath.exists() else {}   # merge across runs
    failed = False
    for spec in sys.argv[2:]:
        if "=" in spec:
            name, ref = spec.split("=", 1)
        elif ":" in spec:
            name, ref = spec.split(":", 1)
        else:
            name, ref = spec, spec
        if not NAME_RE.fullmatch(name):
            print(f"SKIP {name!r}: icon name must match [A-Za-z0-9_-]+ (it becomes a filename)")
            failed = True; continue

        dark = None
        if "=" in spec:
            if re.match(r"[a-z][a-z0-9+.-]*://", ref, re.IGNORECASE):
                print(f"FAIL {name:<16} {ref} is a URL: this skill works offline, pass a local file")
                failed = True; continue
            p = pathlib.Path(ref)
            if not p.is_file() or p.suffix.lower() not in LOCAL_EXT:
                print(f"FAIL {name:<16} {ref} is not a local .svg/.png/.webp/.jpg file")
                failed = True; continue
            src, data, ext = "local", p.read_bytes(), p.suffix.lower().lstrip(".")
        else:
            try:
                src, entry = iconpack.resolve(ref)
            except iconpack.Miss as e:
                print(f"FAIL {name:<16} {e}")
                failed = True; continue
            data, ext = entry["svg"].encode("utf-8"), "svg"
            dark = entry.get("dark")
            if src == "lucide":
                # concept icon, not a brand logo: tinting it to the diagram's slate ink is fine
                data = data.replace(b'stroke="currentColor"', b'stroke="#3d4660"')
                data = data.replace(b'stroke-width="2"', b'stroke-width="1.7"')

        # build.py embeds whichever <name>.* sorts first, so a re-pick must not leave the old file
        for old in [*outdir.glob(f"{name}.*"), *outdir.glob(f"{name}_dark.*")]:
            if old != mpath:
                old.unlink()
        path = outdir / f"{name}.{ext}"
        path.write_bytes(data)
        out = {"source": src, "file": path.name, "bytes": len(data)}
        if iconpack.white_fill(data):
            out["white_fill"] = True
            out["note"] = ("white fill detected; MAY be a false positive (an inner detail on a colored "
                           "logo). Inspect the SVG; only use a dark tile if the mark is white overall. "
                           "Never recolor.")
        if dark:
            dpath = outdir / f"{name}_dark.svg"
            dpath.write_text(dark, encoding="utf-8")
            out["dark_file"] = dpath.name
        manifest[name] = out
        flag = " [WHITE FILL -> dark tile]" if out.get("white_fill") else ""
        if dark:
            flag += f" +{name}_dark.svg (dark-theme group label)"
        print(f"OK   {name:<16} {src:<8} {len(data):>7}B .{ext}{flag}")
    mpath.write_text(json.dumps(manifest, indent=2))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
