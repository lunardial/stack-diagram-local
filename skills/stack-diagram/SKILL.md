---
name: stack-diagram
description: "Create cloud-architecture diagrams of Azure, AWS and Google Cloud systems, tech stacks and service topologies with the vendors' official icons, grouped containers and clean orthogonal arrows, delivered as self-contained HTML, a PNG image, a React/TSX component, an editable draw.io file, or a live artifact. Works fully offline. Use this skill whenever the user asks for an architecture / system / stack / infra diagram (including one of an existing codebase), a cloud topology, or wants services arranged into a picture of how they connect, in any language, even if they don't name an output format."
license: MIT (see LICENSE); bundled fonts are SIL OFL 1.1; bundled Lucide icons are ISC
compatibility: Python 3.9+, no network access needed. PNG and draw.io output need Playwright with Chromium, Chrome or Edge.
---

# stack-diagram

Produces engineering-drawing-style architecture diagrams: official icons on white tiles, labeled group boxes (like cloud-vendor VPC diagrams), orthogonal arrows with monospace labels, on a cool graph-paper background. One self-contained HTML file is the source of truth; PNG / TSX / draw.io / artifact are derived from it.

**Everything runs offline.** No script opens a network connection. Icons come from packs inside the skill: generic glyphs and Lucide icons are bundled, and the Azure, AWS and Google Cloud packs are built once by the user from the vendors' own zip files (`scripts/setup_icons.py`, see the README). Never try to download an icon, a font or a library, and never offer to.

## Requirements

- Python 3.9+, standard library only
- Playwright with Chromium, Chrome or Edge for `render_png.py` and `to_drawio.py` (they open a local file and need no network). On the user's machine Playwright belongs in a virtual environment. Run these two scripts with the first Python that has it: `.venv` in the working folder, then `~/.venvs/stack-diagram`, then the current one (`bin/python`, on Windows `Scripts\python.exe`). **Never `pip install` into the global Python.**
- The vendor packs the diagram needs in `assets/packs/` (`azure.json`, `aws.json`, `gcp.json`). If one is missing, `pick_icons.py` says so: tell the user which pack is missing and draw that node with a Lucide pictogram and its full name meanwhile. Don't stop the diagram.

## Workflow

1. Settle the content (nodes, groups, edges)
2. Pick icons: `scripts/pick_icons.py`
3. Plan coordinates: read `references/geometry.md`
4. Write the draft from `assets/template.html`, check it with `scripts/check_layout.py`, then build: `scripts/build.py`
5. **Render a PNG and look at it** before delivering
6. Deliver in the requested format(s)

## Step 1: Content

From the user's list of technologies/services, decide:

- **Nodes**: each service = one node (its full name + a short lowercase role like `http server`, `sql db`)
- **Groups**: draw a box around things that share a runtime, vendor, network or repo (a cloud box containing a region and a VNet/VPC; a monorepo box for tooling). Nesting two levels deep is normal for cloud diagrams; deeper gets noisy. Write group labels in the brand's own casing.
- **Edges**, three kinds:
  - accent-colored solid = the primary request/data flow (one continuous path reads best; every edge of one path has the same color, from the first node to the last)
  - neutral solid = secondary internal connections
  - neutral dashed = dev-time / deploy-time relationships (CI, IaC deploy)

**List every connection the user asked for as `from -> to` before drawing**, following each path to its end: "the app reaches the database through a private endpoint" is two edges, app -> endpoint and endpoint -> database. Step 4 prints the edges you drew, to compare with this list.

If the user gave only a flat list of services, infer sensible groups and flows from what they are. Only ask when a service is ambiguous enough that the diagram would be wrong either way.

When the user asks for the architecture of a codebase (or you are working in one), draw what it runs, not what a one-line description implies. Everything you need is in the files: read them, never query the live cloud account for it. Find the services in the infra and deploy config (Bicep and ARM templates, `azure.yaml`, CloudFormation, SAM and CDK, Terraform, `app.yaml`, `cloudbuild.yaml`, `Dockerfile`, `docker-compose.yml`, Kubernetes manifests), the dependency manifests (`package.json`, `pyproject.toml`, `go.mod`, `*.csproj`, `pom.xml`...; an Azure, AWS or Google Cloud SDK names the service it talks to), the CI workflows, and the environment variable names in `.env.example` or the config code (never read the values in `.env`). Every SDK and every service URL or API key is a node to draw or to leave out on purpose; monitoring, secrets, identity, queues and email are the ones most often missed. In a monorepo, each app that deploys on its own is its own node. Services outside the three clouds follow the pictogram rule in Step 2. In the reply, list what you found but left out, so the user can ask for it.

## Step 2: Icons

```bash
python3 scripts/pick_icons.py <icons-dir> "azure:azure" "app:azure/app-service" "vnet:azure/vnet" "sql:azure/sql-database" "vault:azure/key-vault"
python3 scripts/pick_icons.py <icons-dir> "aws:aws" "vpc:aws/vpc" "fargate:aws/fargate" "s3:aws/s3" "user:aws/General-User"
python3 scripts/pick_icons.py <icons-dir> "run:gcp/cloud-run" "lb:gcp/load-balancing" "sql:gcp/cloud-sql"
python3 scripts/pick_icons.py <icons-dir> user browser "cron:lucide/clock" "queue:lucide/layers" "logo=./their-logo.svg"
```

Spec forms: `name:azure/<Name>`, `name:aws/<Name>`, `name:gcp/<Product>` (vendor packs), `name:generic/<glyph>` (`user`, `browser`, `device`, `internet`, `server`), `name:lucide/<icon>` (the bundled Lucide set; a miss lists its names), a bare `name` (a generic or Lucide name), `name=PATH` (a local file the user gave you; URLs are refused), and `azure` / `aws` for the vendor mark in a group label. The script writes `<name>.svg` files plus `manifest.json` into the icons dir, saves `<name>_dark.svg` when the vendor has a dark variant (for group labels), and flags icons whose fill is white.

Rules that matter more than the mechanics:

- **Exact names only.** A vendor lookup matches the package's own names, short forms and acronyms, never a partial match: a near miss could put the wrong service's icon in a diagram. A miss prints every name the pack has; pick the right one from that list.
- **Never recolor or reshape a vendor icon.** Users notice, and Microsoft's terms forbid cropping, flipping, rotating or distorting its icons. If a mark is white or too light for a white tile, put it on a dark tile (`tile dark`) instead. The manifest's `white_fill` flag is a heuristic, so glance at the SVG first.
- **Use an icon only for the service it stands for.** Never use a vendor's icon to represent something else, such as the user's own product.
- **Products outside the packs** (GitHub, Datadog, an on-prem appliance...): if the user supplies the official logo file, pass it as `name=PATH`. Otherwise use a Lucide pictogram that says what the thing does (`gh:lucide/git-branch`, `mon:lucide/activity`) and write the product's name under it. Never draw or imitate a logo.
- **Abstract concepts get pictograms, not text.** "cron", "queue", "cache", "webhook receiver", "dev environment" have no brand: use a Lucide icon. No text-in-a-tile, no emoji.
- **Non-brand nodes** (user, browser, internet, device, bare-metal server) use the generic glyphs or Lucide; tinting those to the diagram's ink is fine (`pick_icons.py` does it for Lucide). Inside an AWS area use AWS's general icons instead (see `references/vendors.md`).
- **Each vendor has its own drawing rules: read `references/vendors.md` before drawing Azure, AWS or Google Cloud.** A vendor's rules apply only inside that vendor's group; everything outside it keeps the normal tiles, groups, edges and legend.
- **Group-label icons render at 14px**, so they need a square glyph. Group labels sit on the group's tint, not on a white tile: in the dark theme a mark with black parts vanishes there. Use the template's `lt`/`dk` pair when a `<name>_dark` file exists; otherwise add class `plate` to the label's `<img>` (white backing, dark theme only).
- Raster logos (png/webp) given as `name=PATH` are fine: the build embeds everything as data URIs, so nothing is loaded at view time.

## Step 3: Layout

Read `references/geometry.md` for the coordinate system, spacing constants, and, most importantly, the **edge anchoring rules that prevent arrows from running through label text**. The one-line version: a node is its tile *plus* the text under it; vertical arrows connect node-box boundaries, never tile-to-tile through text.

## Step 4: Build

Copy `assets/template.html`, replace the sample GROUPS / EDGES / NODES / header sections with yours (the template's markup doubles as format documentation), then inline the assets. Set `lang` on `<html>` to the language of the diagram's labels (`en` by default; `ja` for Japanese so browsers pick Japanese glyph variants). Two options the template already carries: a **dark variant** (`data-theme="dark"` on `<html>`; tiles stay white so logos survive, and arrowheads and legend swatches follow the tokens), and a "deploy to platform X" edge where X is a group, not a node: point the arrow at the most representative node *inside* the group and label the edge (`deploy`).

```bash
python3 scripts/check_layout.py my-diagram.html      # repair and repeat, 2 rounds at most
python3 scripts/build.py my-diagram.html <icons-dir> out.html --fonts <skill>/assets/fonts
```

`check_layout.py` finds crossed ports, edges through text or unrelated groups, labels on lines and borders, overlaps and empty groups from the coordinates alone, so it works without a browser. **Repair everything under `FIX`** by moving coordinates, never by deleting a connection; each line gives the coordinates, so don't write code to find them. Repair all of them in one edit, then check again. **Stop after 2 rounds**: deliver what you have, tell the user what is left under `FIX`, and offer a draw.io file (Step 6) to finish it by hand. Compare `CONNECTIONS` with your list from Step 1 and add what is missing. `LOOK` needs no repair (two unrelated edges may cross; that beats a long detour), but take an easy improvement along while repairing.

Icons are referenced in markup as `%%ICON_<name>%%`; fonts as `%%FONT_DISPLAY%%` (Geist) / `%%FONT_JBM%%` (JetBrains Mono), read from `assets/fonts/fonts.json`. The build fails loudly on unresolved tokens. Keep every color and font behind the CSS custom properties already in the template: tweak the tokens, not scattered values. The diagram has no footer; don't add credits or links to it.

**Never read a built file whole.** Its two font lines alone are about 80K characters of base64, and each icon adds 1 to 5K more, enough to flood the context window. To change an existing diagram, edit the draft and rebuild. When only the built file exists, read it with the data URIs cut short, then edit its markup in place; a new icon goes in as `%%ICON_<name>%%`, and running the built file through `build.py` again fills it in.

```bash
sed -E 's#(;base64,)[A-Za-z0-9+/=]{64,}#\1...#g' out.html
```

The same goes for the packs in `assets/packs/`: they are megabytes of SVG text. Never read one whole; `pick_icons.py` is the way in, and its miss message lists the names.

## Step 5: Verify by looking

Render and actually read the image:

```bash
python3 scripts/render_png.py out.html check.png --selector .canvas --scale 2
```

If the diagram contains Japanese text, the render host needs a Japanese font, or CJK characters silently come out in Chinese glyph variants. The script warns when none is installed; the template's font stack already names the Noto JP faces.

Checklist while looking at it:
- Every connection the user asked for is there, and no group is empty
- No arrow crosses label text; no arrowhead lands inside text
- Edges of one node don't cross each other; no edge passes through a group it has nothing to do with
- Edges sharing one face of a node sit 16px apart, centered on the face
- Edge labels readable (they have a paper-colored halo; confirm it's working)
- Every icon visible (white-on-white is the classic failure, fixed with a dark tile), including group-label icons in the dark render
- Group labels sit in their group's top-left corner, clear of nodes and edges; each group's left and right padding match
- Nothing sticks out of its group box; nothing clipped at the canvas edge

Fix and re-render until clean. This loop is cheap; shipping a diagram with overlapping text is not.

**No browser** (the script prints `NO BROWSER`): in a sandbox without network, such as Microsoft 365 Copilot's, don't try to install one, and don't draw a substitute image with another tool. Check the draft by arithmetic instead: rely on `check_layout.py` (Step 4). Then deliver the HTML and say that it wasn't checked visually and that PNG and draw.io output aren't available there. On the user's own machine, give them the virtual environment commands from the script's docstring and let them run them.

## Step 6: Deliver

- **HTML** (default): the built file itself. Self-contained, works offline.
- **PNG**: always produced by screenshotting the built HTML with headless Chromium (`render_png.py`, `--scale 2` for crisp text), never by drawing a separate image with matplotlib/PIL or an SVG rasterizer: the HTML is the single source of truth. By default the script emits BOTH themes (`out.png` light + `out-dark.png`) with square corners; deliver both unless the user asked for one. `--single` captures the document as authored. Target `.canvas` for just the diagram, `--full-page` for the whole page. Where the host can't return an HTML file, deliver the PNGs.
- **TSX**: convert per `references/tsx.md` (self-contained React component, no deps).
- **draw.io**, when the user wants to edit the diagram by hand: `python3 scripts/to_drawio.py out.html out.drawio`. It reads the built HTML in headless Chromium and keeps the groups, icons, labels and both themes; arrows stay attached, so moving a node in draw.io drags its arrows along. The fonts are embedded, so the file loads nothing from the network. The user opens it in draw.io Desktop or the VS Code draw.io extension, both of which work offline; don't send them to the online editor. Only straight path segments (`M`, `L`, `H`, `V`) convert. draw.io can't swap an icon per theme, so where the HTML uses an `lt`/`dk` pair, the light one gets a white backing in dark mode. To check the result, rely on the Step 5 render of the HTML; never open the file in a website.
- **Artifact** (where the environment offers an artifact or page-publishing tool): publish the built HTML with that tool. Everything is already inlined, so a sandbox without network is no problem.

If several formats are requested, build the HTML once and derive the rest from it.

## Stay local

This skill has no gallery, upload or sharing step and never touches the network. Never offer to post, publish or upload a diagram anywhere; deliver it only as files (or an artifact the user asks for). Never copy icons or packs out of the skill except into a diagram's icons dir.
