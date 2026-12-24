# Contributing

This is a small personal project. Issues for bugs and ideas are welcome; for a pull request, open an issue first.

## Rules that keep the repository safe

- **No vendor icons.** Never commit Azure, AWS or Google Cloud icons, packs (`assets/packs/azure.json`, `aws.json`, `gcp.json`) or their zip files. They are ignored by git, and `tools/check_local.py` fails if one appears.
- **No network.** The skill's scripts must never open a network connection: no `urllib`, `http`, `socket`, `requests` or similar, and no URLs in the template or in the draw.io files the skill writes. `tools/check_local.py` checks this too.
- **Only freely licensed bundled assets.** A bundled icon or font needs a license that allows redistribution (MIT, ISC, OFL...), with its license text next to it.
- **No sharing step.** No upload, gallery or publishing feature.

Run the guard before every commit:

```bash
python3 tools/check_local.py
```

## Testing a change

The scripts need Python 3.9+ and use only the standard library; `render_png.py` and `to_drawio.py` also need Playwright with Chromium, Chrome or Edge, in a virtual environment (see the README). Test a change the way the agent works in `SKILL.md`: pick icons, build the HTML, render the PNGs, and look at them. Don't commit the PNGs.

If the change touches packaging, run `python3 tools/pack_skill.py` and check its report.
