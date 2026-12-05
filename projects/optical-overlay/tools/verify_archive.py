"""Check file digests, experiment/archive identity and local documentation links."""
import hashlib
from pathlib import Path
import re
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_EXTENSIONS = {".csv", ".log", ".npz"}

def check_files():
    names = set()
    files = ROOT / "MANIFEST.sha256"
    for line in files.read_text().splitlines():
        digest, name = line.split("  ", 1)
        target = ROOT / name
        if name in names or not target.is_relative_to(ROOT) or ".." in target.parts:
            raise ValueError(f"Invalid manifest path: {name}")
        names.add(name)
        if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch: {name}")
        if target.suffix != ".md":
            continue
        for link in re.findall(r"!?(?:\[[^\]]*\])\(([^)]+)\)", target.read_text()):
            if not link.startswith(("https://", "http://", "#")):
                disk_path = target.parent / link.split("#", 1)[0]
                if not disk_path.exists():
                    raise ValueError(f"Missing local link in {name}: {link}")
    return len(names)


def check_archives():
    members = 0
    evidence_members = 0
    packages = sorted((ROOT / "archives").glob("*.zip"))
    if len(packages) != 10:
        raise ValueError("Expected ten original experiment packages")
    for name in packages:
        study = ROOT / "experiments" / name.stem
        published_hashes = {
            hashlib.sha256(path.read_bytes()).digest()
            for path in study.rglob("*") if path.is_file() and path.suffix in EVIDENCE_EXTENSIONS
        }
        with ZipFile(name) as archive:
            invalid = archive.testzip()
            if invalid is not None:
                raise ValueError(f"{name.name} archive checksum mismatch: {invalid}")
            for entry in archive.infolist():
                if entry.is_dir():
                    continue
                members += 1
                if Path(entry.filename).suffix in EVIDENCE_EXTENSIONS:
                    if hashlib.sha256(archive.read(entry)).digest() not in published_hashes:
                        raise ValueError(f"Archived evidence missing from {study.name}: {entry.filename}")
                    evidence_members += 1
    if members != 175:
        raise ValueError(f"Expected 175 archive members, found {members}")
    return members, evidence_members


if __name__ == "__main__":
    print(f"Verified {check_files()} manifest entries and local Markdown links")
    members, evidence_members = check_archives()
    print(f"Verified {members} archived files for ZIP integrity")
    print(f"Matched {evidence_members} archived data and log members to published study files")
