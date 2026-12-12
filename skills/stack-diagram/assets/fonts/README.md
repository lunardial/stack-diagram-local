# Bundled fonts

`fonts.json` holds two fonts as base64 WOFF2, keyed by name. Keeping them in JSON lets the skill run on hosts that accept only text and JSON files.

| Key | Font | License |
|---|---|---|
| `Geist` | Geist 1.800 (variable, Latin subset, Fontsource build) | SIL OFL 1.1, see `OFL-Geist.txt` |
| `JetBrainsMono` | JetBrains Mono (variable, Latin subset) | SIL OFL 1.1, see `OFL-JetBrainsMono.txt` |

Both are unchanged apart from subsetting. `build.py` embeds them into each generated diagram as data URIs.
