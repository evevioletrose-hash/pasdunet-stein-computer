"""Stage a reviewed, single-world WEB2 edition; no implicit publication."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import shutil

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read(path, limit):
    if not path.is_file() or path.stat().st_size > limit:
        raise ValueError(f"Missing or oversized: {path}")
    return path.read_bytes()

def resource(root, name):
    if not isinstance(name, str) or not re.fullmatch(r"(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.json", name):
        raise ValueError(f"Invalid resource path: {name!r}")
    p = (root / name).resolve()
    if not p.is_relative_to(root.resolve()):
        raise ValueError("Resource escapes source")
    return p

def stage(source, bundle, destination):
    raw = read(source / "edition.json", 16384)
    edition = json.loads(raw)
    if edition["format"] != "stein.web.edition" or edition["version"] != 1 or edition["world"] != "world.json":
        raise ValueError("Expected WEB2 edition v1 with world.json")
    if not re.fullmatch(r"[ -~]{1,48}", edition["title"]):
        raise ValueError("Invalid title")
    themes = edition["themes"]
    default = edition["defaultTheme"]
    if not isinstance(themes, list) or len(themes) > 16 or type(default) is not int or not -1 <= default < len(themes):
        raise ValueError("Invalid themes")
    files = {"edition.json": raw}
    for theme in themes:
        name = theme["palette"]
        if not name.startswith("palettes/") or not 1 <= len(theme["label"]) <= 64:
            raise ValueError("Invalid palette declaration")
        roles = theme["roles"]
        if len(roles) != 4 or any(not re.fullmatch(r"[ -~]{1,130}", role) for role in roles):
            raise ValueError("Invalid theme roles")
        leaf = read(resource(source, name), 65536)
        json.loads(leaf)
        files[name] = leaf
    envelope = json.loads(read(bundle / "bundle.json", 65536))
    if envelope["format"] != "yggdrasil.bundle.lab" or envelope["version"] != 1 or len(envelope["roots"]) != 1:
        raise ValueError("Expected single-root YGG bundle")
    root = envelope["roots"][0]
    package, revision = root["package"], root["revision"]
    if not re.fullmatch(r"[a-zA-Z0-9_.-]+", package) or package in (".", "..") or type(revision) is not int or revision < 1:
        raise ValueError("Invalid package identity")
    directory = bundle / "packages" / package / str(revision)
    manifest_raw = read(directory / "package.json", 65536)
    if sha(manifest_raw) != root["sha256"]:
        raise ValueError("Package seal mismatch")
    manifest = json.loads(manifest_raw)
    if (manifest["format"], manifest["version"], manifest["id"], manifest["revision"]) != ("yggdrasil.package.lab", 2, package, revision):
        raise ValueError("Package identity mismatch")
    if manifest["dependencies"] or manifest["imports"]:
        raise ValueError("Only self-contained packages are supported")
    if len(manifest["assets"]) != 1 or manifest["assets"][0] != {"id":"world","type":"stein.atlas.world","schema":"stein.atlas.world/1","members":{"document":"world.json"}}:
        raise ValueError("Expected one ATLAS world asset")
    members = manifest["members"]
    if len(members) != 1 or members[0]["path"] != "world.json" or members[0]["class"] != "document":
        raise ValueError("Expected one document member")
    world = read(directory / "world.json", 65536)
    if len(world) != members[0]["bytes"] or sha(world) != members[0]["sha256"]:
        raise ValueError("World member seal mismatch")
    json.loads(world)  # Native/browser admission remains separate.
    files["world.json"] = world
    if destination.exists():
        raise ValueError("Destination exists; choose a fresh staging directory")
    partial = destination.with_name(destination.name + ".partial")
    if partial.exists():
        raise ValueError("Partial staging directory already exists")
    partial.mkdir(parents=True)
    try:
        for name, data in files.items():
            target = resource(partial, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        partial.rename(destination)
    except Exception:
        shutil.rmtree(partial)
        raise
    print("WEB EDITION STAGED", destination)
    print("YGG source:", package, revision, root["sha256"])
    for name, data in files.items():
        print(sha(data), len(data), name)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle", type=Path)
    p.add_argument("destination", type=Path)
    p.add_argument("--source", type=Path, default=Path(__file__).resolve().parent)
    args = p.parse_args()
    stage(args.source, args.bundle, args.destination)
