"""Check format 1 toolbar sources and reproduce store packages."""
import argparse
import hashlib
from pathlib import Path

import browser_kit
import kit

ROOT = Path(__file__).resolve().parents[1]


def packages():
    for source in sorted((ROOT / "extensions").iterdir()):
        raw = browser_kit.pack(source)
        manifest = kit.check(raw)
        name = f"{manifest['id']}-v{manifest['version']}"
        yield name, kit.pack(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "pack"])
    parser.add_argument("--tag", help="Build just the matching extension and version")
    args = parser.parse_args()
    hashes = []
    output = ROOT / "dist"
    for name, data in packages():
        if args.tag and args.tag != name:
            continue
        filename = name + ".enzx"
        hashes.append(f"{hashlib.sha256(data).hexdigest()}  {filename}\n")
        if args.command == "pack":
            output.mkdir(exist_ok=True)
            (output / filename).write_bytes(data)
    if not hashes:
        parser.error("No extension matches this tag")
    if args.command == "pack":
        (output / "SHA256SUMS").write_text("".join(hashes), encoding="ascii")
    print("".join(hashes), end="")


if __name__ == "__main__":
    main()
