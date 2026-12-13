"""Pack the independent toolbar tools and hash their exact portable bytes."""

import json
from pathlib import Path



def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return result


def pack(source):
    manifest = json.loads(
        (source / "manifest.json").read_bytes(), object_pairs_hook=unique
    )
    if manifest["id"] != source.name or manifest["enzim_manifest_version"] != 1:
        raise ValueError(f"Unexpected package identity in {source.name}")
    if manifest.pop("icon") != {"file": "icon.svg"}:
        raise ValueError("Expected a sibling icon.svg")
    manifest["icon"] = {"svg": (source / "icon.svg").read_text(encoding="utf-8")}
    data = (
        json.dumps(manifest, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()
    if len(data) > 16384:
        raise ValueError("Package exceeds 16 KiB")
    return data
