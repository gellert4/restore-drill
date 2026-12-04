# Restore Drill

A copy can have the right filenames, sizes and timestamps and still contain the wrong bytes. Restore Drill records a known-good folder, then compares it to a restored copy and reports changed, missing and unexpected files.

## Reproduce a failed restore

With Python 3.12+:

```sh
python demo.py
python -m unittest -v
```

The demo creates its own temporary folders, verifies a clean copy, replaces one byte, removes a file and adds another. All three discrepancies are reported.

## Use it in a backup job

```sh
python drill.py capture original-folder manifest.json
python drill.py verify restored-folder manifest.json
```

Capture the manifest while the source is stable and keep it separately. The verifier returns **0** for a match, **1** for differences, **2** if it could not complete the check. It streams file contents through SHA-256 in 1 MiB chunks; memory for the index grows with the number of paths. Writes to the manifest use a temporary file in the same directory and an atomic replacement.

The check covers regular file paths and bytes. Empty directories, permissions and filesystem metadata are outside its scope. Links inside the tree are rejected. This is a restore drill for a trusted manifest; it does not authenticate whoever supplied that manifest.
