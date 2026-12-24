# stack-diagram-local

**English** | [日本語](docs/README.ja.md)

An agent skill that draws Azure, AWS and Google Cloud architecture diagrams with the vendors' official icons, and runs **fully offline**. Nothing it does opens a network connection, so it works in sandboxes that have none, such as the code sandbox of Microsoft 365 Copilot agents.

Derived from [caru-ini/stack-diagram](https://github.com/caru-ini/stack-diagram) (MIT). The drawing engine is the same; this project differs in four ways:

- **No network, ever.** The skill's scripts never connect anywhere. A guard in CI checks this on every push.
- **Azure, AWS and Google Cloud only.** Their icons come from packs you build once from the official zip files you download yourself. Other products are drawn with a bundled pictogram and their name.
- **No sharing.** There is no gallery, upload or publishing step.
- **No footer** in the finished diagram.

## How it works

| What | Where it comes from | In this repository? |
| --- | --- | --- |
| Drawing engine (template, `build.py`, `render_png.py`, `to_drawio.py`) | this repository | yes |
| Fonts (Geist, JetBrains Mono) | bundled, SIL OFL 1.1 | yes |
| Generic glyphs (user, browser, server...) | bundled, MIT | yes |
| Lucide icons (about 100 common pictograms) | bundled, ISC | yes |
| Azure icons | your own download from Microsoft | **no** |
| AWS icons | your own download from AWS | **no** |
| Google Cloud icons | your own download from Google | **no** |

The vendors offer their icons for architecture diagrams and documentation and keep the other rights, so this repository never contains them. You download each package from its official page and `setup_icons.py` turns it into a pack inside your copy of the skill. Git ignores those packs, and the CI guard fails if one is ever committed.

## Set up

1. Get the skill: clone this repository, or download `stack-diagram.zip` from [Releases](https://github.com/lunardial/stack-diagram-local/releases/latest).
2. Download the icon packages you need from the vendors' official pages. Read each vendor's terms there.

   | Vendor | Official page | File to download |
   | --- | --- | --- |
   | Azure | [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/) | `Azure_Public_Service_Icons_V*.zip` |
   | AWS | [AWS architecture icons](https://aws.amazon.com/architecture/icons/) | the icon package, `Icon-package_*.zip` |
   | Google Cloud | [Google Cloud icons](https://cloud.google.com/icons) | `core-products-icons.zip` and `category-icons.zip` |

3. Build the packs. Pass every zip you downloaded; the vendor is recognized from the contents.

   ```bash
   python3 skills/stack-diagram/scripts/setup_icons.py ~/Downloads/Azure_Public_Service_Icons_V*.zip
   ```

   This writes `skills/stack-diagram/assets/packs/azure.json` (and `aws.json`, `gcp.json` for the others). Only the service and product SVGs are packed, unchanged; the PDFs and slide decks in the zips are left out. Run it again when a vendor releases new icons.

<details>
<summary>Azure from the command line</summary>

The download page asks you to agree to Microsoft's terms first, and a command skips that step, so read them [there](https://learn.microsoft.com/azure/architecture/icons/) before you run this. In short: the icons are for architecture diagrams, training materials and documentation; don't crop, flip or rotate them, and don't use them for your own product.

```powershell
# Windows (PowerShell)
$zip = "$HOME\Downloads\Azure_Public_Service_Icons_V25.zip"
curl.exe -fL -o $zip https://arch-center.azureedge.net/icons/Azure_Public_Service_Icons_V25.zip
python skills/stack-diagram/scripts/setup_icons.py $zip
```

```bash
# macOS / Linux
curl -fL -o ~/Downloads/Azure_Public_Service_Icons_V25.zip https://arch-center.azureedge.net/icons/Azure_Public_Service_Icons_V25.zip
python3 skills/stack-diagram/scripts/setup_icons.py ~/Downloads/Azure_Public_Service_Icons_V25.zip
```

V25 was current in December 2026. If the address no longer works, take the new version number from the download page.

</details>

Skip any vendor you don't draw. When a diagram needs a pack that isn't there, the skill says so and draws that node with a pictogram meanwhile.

## Use it with a coding agent

Copy or link `skills/stack-diagram` into your agent's skills folder (for Claude Code, `~/.claude/skills/`), with the packs built in it. Then ask for a diagram:

> Draw our Azure setup: Front Door in front of App Service in Japan East, App Service talks to Azure SQL Database and Key Vault through private endpoints in the VNet.

The result is one self-contained HTML file (fonts and icons inlined, opens offline), plus light and dark PNGs if you ask. The skill can also write a React component, or a draw.io file to edit by hand in draw.io Desktop or the VS Code draw.io extension (fonts and icons embedded, so it opens offline too).

It can also draw the system in a repository. It reads the infra config (Bicep, CloudFormation, Terraform...), the dependencies, the CI workflows and the environment variable names, and tells you which services it left out:

> Draw the architecture of this repo.

### PNG and draw.io output

HTML needs only Python. PNG and draw.io files also need Playwright, which goes in a virtual environment so that your global Python stays clean. Once per machine:

```bash
# macOS / Linux
python3 -m venv ~/.venvs/stack-diagram
~/.venvs/stack-diagram/bin/python -m pip install playwright
```

```powershell
# Windows (PowerShell)
python -m venv $HOME\.venvs\stack-diagram
& $HOME\.venvs\stack-diagram\Scripts\python.exe -m pip install playwright
```

The skill looks for a `.venv` in the working folder first, then for this one. It uses your installed Chrome or Edge; if you have neither, run the same Python with `-m playwright install chromium`. This setup needs the network; drawing doesn't. To undo it, delete the `stack-diagram` folder in `.venvs`.

### GitHub Copilot

Works with agent mode in VS Code, the Copilot CLI and the Copilot cloud agent. Copy the folder, with the packs built in it, to one of these places:

| Where | Path |
| --- | --- |
| All your projects (your machine only) | `~/.copilot/skills/stack-diagram/` |
| One repository | `.github/skills/stack-diagram/` |

```bash
mkdir -p ~/.copilot/skills
cp -r skills/stack-diagram ~/.copilot/skills/
```

Then ask for a diagram in agent mode, or type `/stack-diagram`. Your prompt and the files Copilot reads still go to Copilot's model; only the skill's scripts are offline. If you put the skill in a repository, don't commit the vendor packs to a public one.

## Use it in Microsoft 365 Copilot

Agent skills in Microsoft 365 Copilot run their scripts in a sandbox without network, and a skill package may contain only certain file types (no `.svg` or `.woff2`) within size limits. This skill keeps every icon and font in JSON for that reason. To make the package:

```bash
python3 tools/pack_skill.py                 # writes dist/stack-diagram-skill.zip
```

`pack_skill.py` checks the package against those limits (file types, at most 350 files and 3 folder levels, 25 MB per file, 50 MB in all, `SKILL.md` under 20,000 characters) and lists which vendor packs it includes. Then upload the zip in one of two places:

- **An agent**: in Agent Builder, **Configure** > **Skills** > **Add**.
- **Your own Copilot Chat**: **Plugins** > **Add** > **Upload** (needs Microsoft Copilot (Premium)).

Use this zip, not `stack-diagram.zip` from Releases: Copilot needs `SKILL.md` at the root of the zip. If the sandbox can't start a browser, you get the HTML only, without PNG or draw.io files.

**The zip contains the vendor icons you packed.** Keep it inside your own organization and never publish it, and make sure that where you upload it fits each vendor's terms. That decision is yours.

## Licenses and trademarks

- Code and docs: MIT, see [`LICENSE`](LICENSE). Derived from caru-ini/stack-diagram, whose copyright notice is kept.
- Fonts: SIL Open Font License 1.1, see `skills/stack-diagram/assets/fonts/`.
- Lucide icons: ISC (some MIT, via Feather), see `skills/stack-diagram/assets/packs/LICENSE-lucide.txt`.
- Azure, AWS and Google Cloud icons are not part of this repository. They belong to Microsoft, Amazon Web Services and Google, and you obtain them under each vendor's terms. Microsoft permits its icons in architecture diagrams, training materials and documentation, and asks that they not be cropped, flipped, rotated or distorted; the skill never changes an icon.
- All product names and logos are trademarks of their owners. Their use in a diagram does not imply endorsement, and this project is not affiliated with or endorsed by Microsoft, Amazon Web Services or Google.
