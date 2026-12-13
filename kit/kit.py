"""Conservative format 1 toolbar profile for the preview."""

import io
import json
import re
import xml.etree.ElementTree as ET
import zipfile

NETWORK = {
    "playback": ["returnyoutubedislikeapi.com"],
    "segments": ["sponsor.ajay.app"],
    "archive": ["archive.org", "web.archive.org", "archive.today"],
    "images": ["lens.google.com", "www.bing.com", "tineye.com", "yandex.com"],
    "media": ["user-selected media URL"],
    "gain": [],
    "night": [],
    "cache": [],
    "consent": [],
    "recipes": [],
}


def require(condition):
    if not condition:
        raise ValueError("Unsupported format 1 toolbar manifest")


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def check(raw):
    require(len(raw) <= 16384)
    m = json.loads(raw.decode("utf8"), object_pairs_hook=unique)
    require(
        set(m) - {"icon", "popup_style", "commands", "context_menus"}
        == set(
            "enzim_manifest_version id name version permissions host_permissions toolbar_action".split()
        )
    )
    require(
        type(m["enzim_manifest_version"]) is int and m["enzim_manifest_version"] == 1
    )
    require(re.fullmatch("[a-z][a-z0-9-]{0,47}", m["id"]))
    require(
        re.fullmatch("[A-Za-z0-9 _.+-]{1,48}", m["name"])
        and m["name"] == m["name"].strip()
    )
    require(
        len(m["version"]) <= 20 and re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", m["version"])
    )
    a = m["toolbar_action"]
    require(
        m["permissions"]
        in (
            ["toolbarAction"],
            ["toolbarAction", "contextMenus"],
            ["contextMenus", "toolbarAction"],
        )
        and a in NETWORK
    )
    require(("contextMenus" in m["permissions"]) == ("context_menus" in m))
    if "context_menus" in m:
        require(1 <= len(m["context_menus"]) <= 4)
        for menu in m["context_menus"]:
            require(
                set(menu) == {"title", "context"}
                and re.fullmatch("[a-zA-Z0-9 ]{1,32}", menu["title"])
                and menu["context"] in ("page", "image", "media", "link", "selection")
            )
    sites = m["host_permissions"]
    require(type(sites) == list and len(set(sites)) == len(sites) <= 8)
    for s in sites:
        require(
            len(s) <= 263
            and re.fullmatch(
                r"https://(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}/\*", s
            )
        )
        require(
            s.split(".")[-1][:-2]
            not in (
                "local",
                "internal",
                "localhost",
                "test",
                "invalid",
                "home",
                "lan",
                "onion",
            )
        )
    if a in ("gain", "cache"):
        require(not sites)
    if a in ("playback", "segments"):
        require(
            sites
            and all(
                s
                in (
                    "https://youtube.com/*",
                    "https://www.youtube.com/*",
                    "https://m.youtube.com/*",
                )
                for s in sites
            )
        )
    if "commands" in m:
        require(a == "recipes" and 1 <= len(m["commands"]) <= 3)
        for c in m["commands"]:
            require(
                set(c) == {"name", "steps"}
                and re.fullmatch("[a-zA-Z0-9 ]{1,32}", c["name"])
                and 1 <= len(c["steps"]) <= 3
            )
            for step in c["steps"]:
                require(len(step) == 1)
                op, target = next(iter(step.items()))
                require(
                    op in "hide widen space wrap mono highlight enlarge".split()
                    and target in "aside article p pre code blockquote".split()
                )
    if "popup_style" in m:
        style = m["popup_style"]
        require(
            set(style) == {"layout", "accent"}
            and style["layout"] == "compact"
            and style["accent"]
            in "berry cyan indigo marine mint royal sky teal violet".split()
        )
    if "icon" in m:
        require(list(m["icon"]) == ["svg"])
        svg = m["icon"]["svg"]
        require("<!" not in svg and "<?" not in svg and "&" not in svg)
        root = ET.fromstring(svg)
        ns = "{http://www.w3.org/2000/svg}"
        require(
            root.tag == ns + "svg"
            and root.get("viewBox") == "0 0 24 24"
            and len(list(root.iter())) <= 64
        )
        for el in root.iter():
            require(el.tag in [ns + t for t in "svg path circle".split()])
            for k, v in el.attrib.items():
                require(
                    k
                    in "viewBox fill stroke stroke-width stroke-linecap stroke-linejoin d x y x1 y1 x2 y2 cx cy r rx ry width height points fill-rule".split()
                )
                require(re.fullmatch(r"[A-Za-z0-9., +#\s-]+", v))
    return m


def pack(raw):
    check(raw)
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr(zipfile.ZipInfo("manifest.json"), raw)
    return out.getvalue()
