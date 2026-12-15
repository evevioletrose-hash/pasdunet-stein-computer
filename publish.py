"""Seal the current Pasdunet source for GitHub Pages. Python 3.10+, no dependencies.
Never commit, push, or modify an existing immutable release."""
import hashlib
import json
import os
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "docs"
ID = "pasdu.computer"
ROLES = ["pasdu/background", "pasdu/panel", "pasdu/accent", "pasdu/text"]
ASSETS = [
    {"type": "stein.computer", "id": "computer", "schema": "stein.computer/1", "members": {"document": "computer.json"}},
    {"type": "stein.atlas.world", "id": "home", "schema": "stein.atlas.world/1", "members": {"document": "world.json"}},
    {"type": "art.palette", "id": "theme", "schema": "art.palette/1", "members": {"body": "palette.json"}},
]

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")

def digest(data):
    return hashlib.sha256(data).hexdigest()

def require(ok, message):
    if not ok:
        raise ValueError(message)

def read_json(data):
    def unique(pairs):
        out = {}
        for k, v in pairs:
            require(k not in out, "Duplicate JSON key: " + k)
            out[k] = v
        return out
    def invalid(value):
        raise ValueError("Invalid JSON constant: " + value)
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid)

def publish():
    world = (ROOT / "bundle/world.json").read_bytes()
    palette = (ROOT / "bundle/web/palettes/pasdu.json").read_bytes()
    w, p = read_json(world), read_json(palette)
    require(w["version"] == 1 and w["rooms"] and isinstance(w["things"], list), "Expected ATLAS world version 1")
    require(0 <= w["player"]["room"] < len(w["rooms"]), "Invalid starting room")
    for room in w["rooms"]:
        for e in room.get("exits", []):
            require(0 <= e["destination"] < len(w["rooms"]), "Invalid room exit")
    require(p["format"] == "pasdunet.palette.lab" and p["version"] == 1 and p["id"] == "pasdu", "Expected Pasdu palette")
    swatches = {c["swatch_id"]: c["rgba"] for c in p["colours"]}
    for role in ROLES:
        ink = swatches[role.split("/")[1]]
        require(len(ink) == 4 and all(0 <= x <= 1 for x in ink) and ink[3] == 1, "Invalid role colour")
    data = {"computer.json": encode({"format": "stein.computer", "version": 1, "title": "PASDUNET",
            "startup": "crawler", "world": "home", "palette": "theme", "roles": ROLES}),
            "world.json": world, "palette.json": palette}
    require(sum(map(len, data.values())) <= 65536, "Computer exceeds current 64 KiB aggregate payload limit")
    inventory = [{"path": k, "class": "document", "bytes": len(v), "sha256": digest(v)} for k, v in data.items()]
    parent = PUBLIC / "packages" / ID
    root = PUBLIC / "bundle.json"
    previous = 0
    if root.exists():
        header = read_json(root.read_bytes())
        require(header["format"] == "yggdrasil.bundle.lab" and header["version"] == 1 and len(header["roots"]) == 1, "Unexpected current bundle")
        pin = header["roots"][0]
        require(pin["package"] == ID and type(pin["revision"]) is int and 1 <= pin["revision"] < 2**53, "Unexpected current pin")
        previous = pin["revision"]
        old = parent / str(previous)
        manifest = (old / "package.json").read_bytes()
        require(digest(manifest) == pin["sha256"], "Current manifest seal mismatch; restore from Git")
        m = read_json(manifest)
        require(m["id"] == ID and m["revision"] == previous and m["assets"] == ASSETS, "Unexpected current manifest")
        for member in m["members"]:
            name = member["path"]
            require(name in data, "Unexpected member")
            body = (old / name).read_bytes()
            require(len(body) == member["bytes"] and digest(body) == member["sha256"], "Current release damaged: " + name)
        if m["members"] == inventory:
            print(f"No changes; revision {previous} is already sealed.")
            return
    parent.mkdir(parents=True, exist_ok=True)
    revisions = [int(p.name) for p in parent.iterdir() if p.is_dir() and p.name.isdecimal()]
    revision = max([previous, *revisions]) + 1
    require(revision < 2**53, "Revision overflow")
    manifest = encode({"format": "yggdrasil.package.lab", "version": 2, "id": ID, "revision": revision,
                       "dependencies": {}, "imports": [], "assets": ASSETS, "members": inventory})
    header = encode({"format": "yggdrasil.bundle.lab", "version": 1,
                     "roots": [{"package": ID, "revision": revision, "sha256": digest(manifest)}]})
    # Stage in the same filesystem; publish immutable member directory first.
    with tempfile.TemporaryDirectory(prefix="seal-", dir=PUBLIC) as temp:
        staged = Path(temp) / "release"
        staged.mkdir()
        for name, body in data.items():
            (staged / name).write_bytes(body)
        (staged / "package.json").write_bytes(manifest)
        destination = parent / str(revision)
        require(not destination.exists(), "Revision already exists")
        staged.rename(destination)
        pointer = Path(temp) / "bundle.json"
        pointer.write_bytes(header)
        os.replace(pointer, root)
    print(f"SEALED PASDUNET revision {revision}: {digest(manifest)}")
    print("Review docs/, then commit and push. Browser boot is a separate test.")

if __name__ == "__main__":
    try:
        publish()
    except (ValueError, KeyError, TypeError, OSError) as exc:
        raise SystemExit(f"PUBLISH REFUSED: {exc}")
