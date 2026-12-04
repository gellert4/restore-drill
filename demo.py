from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory

from drill import capture, verify


def main():
    with TemporaryDirectory() as folder:
        root = Path(folder)
        source = root / "original"
        source.mkdir()
        (source / "clip.txt").write_bytes(b"lap 01\n")
        (source / "notes.txt").write_bytes(b"turn-in markers\n")
        manifest = root / "manifest.json"
        capture(source, manifest)
        restored = root / "restore"
        copytree(source, restored)
        print("Clean restore:", verify(restored, manifest))
        (restored / "clip.txt").write_bytes(b"lap 02\n")
        (restored / "notes.txt").unlink()
        (restored / "temp.txt").touch()
        for kind, name in verify(restored, manifest):
            print(f"{kind:10} {name}")


if __name__ == "__main__":
    main()
