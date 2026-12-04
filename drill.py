"""Check restored files against a manifest captured from a known-good tree."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def inventory(root):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"Expected a directory: {root}")
    entries = {}
    pending = [root]
    while pending:
        for child in pending.pop().iterdir():
            key = child.relative_to(root).as_posix()
            if child.is_symlink() or (hasattr(child, "is_junction") and child.is_junction()):
                raise ValueError(f"Unsupported link: {key}")
            if child.is_dir():
                pending.append(child)
            elif child.is_file():
                entries[key] = digest(child)
            else:
                raise ValueError(f"Unsupported file: {key}")
    return entries


def capture(root, destination):
    destination = Path(destination).resolve()
    if destination.is_relative_to(Path(root).resolve()):
        raise ValueError("Keep the manifest outside the source tree")
    entries = inventory(root)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=destination.parent,
                                     delete=False) as stream:
        tmp = Path(stream.name)
    try:
        tmp.write_text(json.dumps({"version": 1, "files": entries}, indent=2, sort_keys=True)
                       + "\n", encoding="utf-8")
        os.replace(tmp, destination)
    finally:
        tmp.unlink(missing_ok=True)
    return len(entries)


def verify(root, manifest):
    document = json.loads(Path(manifest).read_text(encoding="utf-8"))
    if document["version"] != 1 or not isinstance(document["files"], dict):
        raise ValueError("Unsupported manifest")
    expected = document["files"]
    actual = inventory(root)
    findings = []
    for key in sorted(expected.keys() | actual.keys()):
        if key not in actual:
            findings.append(("missing", key))
        elif key not in expected:
            findings.append(("unexpected", key))
        elif actual[key] != expected[key]:
            findings.append(("changed", key))
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["capture", "verify"])
    parser.add_argument("directory", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "capture":
            print(f"Captured {capture(args.directory, args.manifest)} files")
            return 0
        findings = verify(args.directory, args.manifest)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"Check could not complete: {exc}\n")
    for kind, path in findings:
        print(f"{kind:10} {path}")
    print(f"{len(findings)} discrepancies")
    return int(bool(findings))


if __name__ == "__main__":
    raise SystemExit(main())
