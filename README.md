# enzim Browser extensions

Each directory in [extensions](extensions) is one optional format 1 toolbar tool.
The Browser supplies the implementation. A manifest selects an action, its
sites and its appearance. No tool ships with the Browser; a tool is on once you add it.

## Developer kit

Use Python 3.12 or newer on Linux. No third-party modules are required.

```sh
python3 kit/build.py check
python3 -m unittest discover -s kit
python3 kit/build.py pack
(cd dist && sha256sum -c SHA256SUMS)
```

To add a tool, copy an extension directory, choose a unique lowercase ID
matching the directory name and update the version, name and action. Keep
the icon in the sibling file `icon.svg`. The [format checker](kit/kit.py)
lists the supported action names and network destinations. The packer
embeds the icon in a single portable manifest and writes a deterministic
stored ZIP. Browser performs its own validation at install time.

Increment the version in the manifest and describe the changes in that
tool’s changelog. Tag the reviewed commit with `<id>-v<version>`.
Run `python3 kit/build.py pack --tag archive-lens-v1.3` to reproduce a
single tag from its checkout. For store review select the matching tag
and folder. A tag alone does not publish an extension.

The kit mirrors the enzim store format 1 toolbar profile. These packages
are unsigned build outputs. Only the signed catalogue authorizes installation
from the store.

## First-party releases

Bump the manifest version, update the changelog and run the kit checks above.
Sign an annotated `<id>-v<version>` tag on the reviewed commit with the enzim
SSH signing key and push it. A VPS operator can submit all new tags with
`extensions submit newer`. Review the receipts separately, then approve and
publish them using the [store operator runbook](https://github.com/enz1m/enzim-extension-store/blob/extension-store/docs/catalogue.md#first-party-releases-over-ssh).
