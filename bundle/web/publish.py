"""PUB1: prepare an explicitly reviewed Pasdu web publication. Never pushes."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PASDU = HERE.parent
IDENTITY = "pasdu.world"
TARGET = "face2/editions/pasdu"


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def reject_duplicates(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"Duplicate JSON key: {key}")
        out[key] = value
    return out


def load(raw):
    return json.loads(raw, object_pairs_hook=reject_duplicates,
                      parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))


def canonical(raw):
    return (json.dumps(load(raw), ensure_ascii=False, sort_keys=True,
                       indent=2, allow_nan=False) + "\n").encode("utf-8")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def source_path(name):
    if not isinstance(name, str) or not re.fullmatch(
            r"(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.json", name):
        raise ValueError(f"Invalid resource: {name!r}")
    path = (HERE / name).resolve()
    if not path.is_relative_to(HERE):
        raise ValueError("Resource escapes edition source")
    return path


def sources():
    raw = (HERE / "edition.json").read_bytes()
    edition = load(raw)
    if (edition["format"], edition["version"], edition["world"]) != (
            "stein.web.edition", 1, "world.json"):
        raise ValueError("Expected the WEB2 v1 edition")
    files = {"edition.json": raw}
    for theme in edition["themes"]:
        name = theme["palette"]
        if not isinstance(name, str) or not name.startswith("palettes/"):
            raise ValueError("Expected a palette resource")
        files[name] = source_path(name).read_bytes()
    return files


def bundle_info(bundle):
    envelope = load((bundle / "bundle.json").read_bytes())
    roots = envelope["roots"]
    if len(roots) != 1 or roots[0]["package"] != IDENTITY:
        raise ValueError(f"Unexpected root: {bundle}")
    root = roots[0]
    rev = root["revision"]
    if type(rev) is not int or rev < 1:
        raise ValueError(f"Invalid revision: {bundle}")
    directory = bundle / "packages" / IDENTITY / str(rev)
    manifest = (directory / "package.json").read_bytes()
    if digest(manifest) != root["sha256"]:
        raise ValueError(f"Manifest seal mismatch: {bundle}")
    m = load(manifest)
    if (m["id"], m["revision"]) != (IDENTITY, rev):
        raise ValueError(f"Manifest identity mismatch: {bundle}")
    raw = (directory / "world.json").read_bytes()
    members = m["members"]
    if len(members) != 1 or members[0]["path"] != "world.json" or (
            members[0]["sha256"], members[0]["bytes"]) != (digest(raw), len(raw)):
        raise ValueError(f"World seal mismatch: {bundle}")
    return rev, root["sha256"], raw


def local_bundles():
    paths = [PASDU / "pasdu.ygg"]
    releases = PASDU / "releases"
    if releases.is_dir():
        paths.extend(sorted(releases.glob("*/pasdu.ygg")))
    found = {}
    for path in paths:
        if not path.is_dir():
            continue
        rev, seal, raw = bundle_info(path)
        if rev in found and found[rev][1] != seal:
            raise ValueError(f"Conflicting local revision {rev}")
        found[rev] = (path, seal, raw)
    return found


def public_head(root):
    if git(root, "branch", "--show-current").decode().strip() != "main":
        raise ValueError("Public checkout must be on main")
    if git(root, "status", "--porcelain"):
        raise ValueError("Public checkout is not clean; review your existing work first")
    remote = git(root, "remote", "get-url", "origin").decode().strip()
    if not re.fullmatch(r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)"
                        r"evevioletrose-hash/pasdunet-web(?:\.git)?/?", remote, re.I):
        raise ValueError("Unexpected public origin")
    return git(root, "rev-parse", "HEAD").decode().strip()


def old_file(root, head, name):
    path = f"{head}:{TARGET}/{name}"
    try:
        return git(root, "show", path)
    except subprocess.CalledProcessError:
        return None


def same(a, b):
    return a is not None and b is not None and canonical(a) == canonical(b)


def public_revision(root, head):
    revisions = [1]
    log = git(root, "log", "--format=%s", head, "--", TARGET).decode("utf-8")
    for match in re.finditer(r"^Pasdunet world revision ([0-9]+)$", log, re.M | re.I):
        revisions.append(int(match.group(1)))
    receipt = old_file(root, head, "publication.json")
    if receipt is not None:
        data = load(receipt)
        if (data["format"], data["version"], data["package"]) != (
                "stein.web.publication", 1, IDENTITY):
            raise ValueError("Unexpected public publication receipt")
        rev = data["revision"]
        if type(rev) is not int or rev < 1:
            raise ValueError("Invalid public revision")
        revisions.append(rev)
    return max(revisions)


def prepare(args):
    public = args.public.resolve()
    native = args.native.resolve()
    head = public_head(public)
    if args.prepare:
        git(public, "fetch", "origin", "main")
        if git(public, "rev-parse", "FETCH_HEAD").decode().strip() != head:
            raise ValueError("Public main differs from origin/main; pull and review first")
    world = canonical((PASDU / "world.json").read_bytes())
    if len(world) > 65536:
        raise ValueError("World exceeds the current 64 KiB sealing limit")
    files = sources()
    old_world = old_file(public, head, "world.json")
    world_changed = not same(old_world, world)
    changed = [name for name, raw in files.items()
               if not same(old_file(public, head, name), raw)]
    if not world_changed and not changed:
        print("NO PUBLICATION: world and presentation content unchanged.")
        return
    bundles = local_bundles()
    baseline = public_revision(public, head)
    max_rev = max([baseline, *bundles])
    # Reuse a matching unpublished release, or the existing matching public
    # world for presentation-only changes. Reverting world content needs a
    # new revision if the matching bundle has already been superseded.
    matching = [r for r, (_, _, raw) in bundles.items()
                if same(raw, world) and (r > baseline if world_changed else r == baseline)]
    rev = max(matching) if matching else max_rev + 1
    existing = bundles[rev][0] if matching else None
    if not world_changed and existing is None:
        raise ValueError(f"Presentation-only update needs the local sealed revision {baseline}; "
                         "recover that release first, rather than manufacture a world revision.")
    print("WORLD:", "changed" if world_changed else "unchanged")
    print("PRESENTATION:", ", ".join(changed) if changed else "unchanged")
    print("REVISION:", rev, "(reuse)" if existing else "(new seal)")
    print("PUBLIC BASE:", head)
    if not args.prepare:
        print("PREVIEW ONLY. Run with -Prepare to seal and stage; no automatic push.")
        return
    sealer = native / "tools" / "atlas" / "seal_world.py"
    if existing is None and not sealer.is_file():
        raise ValueError(f"Native sealer not found: {sealer}")
    dest = public / TARGET
    if not dest.is_dir() or not dest.resolve().is_relative_to(public):
        raise ValueError("Public edition directory is missing or escapes checkout")
    # Only the named edition's resources may be copied. Never copy the
    # private repository or touch the runtime. Retired palette files are
    # reported, not silently removed.
    old_names = set(git(public, "ls-tree", "-r", "--name-only", head, "--", TARGET)
                    .decode("utf-8").splitlines())
    managed = {f"{TARGET}/{n}" for n in [*files, "world.json", "publication.json"]}
    stale = sorted(old_names - managed)
    if stale:
        print("Existing extra public files left untouched:", ", ".join(stale))
    with tempfile.TemporaryDirectory(prefix="pasdu-pub1-") as temp:
        temp = Path(temp)
        if existing is None:
            existing = PASDU / "releases" / str(rev) / "pasdu.ygg"
            normalized = temp / "world.json"
            normalized.write_bytes(world)
            subprocess.run([sys.executable, str(sealer), str(normalized),
                            str(existing), IDENTITY, str(rev)], check=True)
        actual_rev, seal, sealed_world = bundle_info(existing)
        if actual_rev != rev or not same(sealed_world, world):
            raise ValueError("Selected release differs from reviewed world")
        staged = temp / "edition"
        subprocess.run([sys.executable, str(HERE / "stage.py"), str(existing),
                        str(staged)], check=True)
        # Legacy sealed snapshots may contain CRLF. Record the source seal
        # separately from the LF public projection, never alter sealed bytes.
        output = {name: (staged / name).read_bytes().replace(b"\r\n", b"\n")
                  for name in [*files, "world.json"]}
        if not world_changed:
            output["world.json"] = old_world
        receipt = {"format": "stein.web.publication", "version": 1,
                   "package": IDENTITY, "revision": rev, "package_sha256": seal,
                   "sealed_world_sha256": digest(sealed_world),
                   "public_world_sha256": digest(output["world.json"]),
                   "resources": {name: digest(raw) for name, raw in output.items()}}
        output["publication.json"] = (json.dumps(receipt, indent=2, sort_keys=True)
                                      + "\n").encode("utf-8")
        if public_head(public) != head:
            raise ValueError("Public checkout changed during staging")
        targets = []
        for name in output:
            path = dest / name
            if not path.resolve().is_relative_to(dest.resolve()):
                raise ValueError(f"Target escapes edition: {name}")
            targets.append(f"{TARGET}/{name}")
        for name, raw in output.items():
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        git(public, "add", "--", *targets)
        # The index is what would actually be published. Detect any Git
        # filters/line-ending conversion that break the receipt.
        for name, raw in output.items():
            indexed = git(public, "show", f":{TARGET}/{name}")
            if indexed != raw:
                raise ValueError(f"Git changed staged bytes: {name}. Do not commit; inspect index.")
    print(git(public, "diff", "--cached", "--stat").decode("utf-8"))
    message = f"Pasdunet world revision {rev}" if world_changed else f"Pasdunet presentation revision {rev}"
    print("PREPARED ONLY. Inspect and test before committing.")
    print(f'git -C "{public}" diff --cached')
    print(f'git -C "{public}" commit -m "{message}"')
    print(f'git -C "{public}" push origin main')
    print("Private source and sealed release remain yours to commit separately.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--native", type=Path, required=True)
    p.add_argument("--public", type=Path, required=True)
    p.add_argument("--prepare", action="store_true")
    try:
        prepare(p.parse_args())
    except (ValueError, OSError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        print(f"PUB1 REFUSED: {exc}", file=sys.stderr)
        sys.exit(1)
