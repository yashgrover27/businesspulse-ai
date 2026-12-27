"""Download the pinned Contoso 100K archive, verify it, extract it."""
import hashlib
import sys
import urllib.request
from pathlib import Path

import py7zr

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
URL = ("https://github.com/sql-bi/Contoso-Data-Generator-V2-Data/releases/"
       "download/ready-to-use-data/csv-100k.7z")
SHA256 = "f05a4a9010e6bb0f52845e7850cc114b5cd8df24dec623b475f74c702057944b"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ingest() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    archive = RAW / "csv-100k.7z"
    if not archive.exists() or sha256(archive) != SHA256:
        print("Downloading...")
        partial = archive.with_suffix(".part")
        try:
            urllib.request.urlretrieve(URL, partial)
        except OSError as exc:
            sys.exit(f"Download failed: {exc}. Check your connection and retry.")
        partial.replace(archive)
    if sha256(archive) != SHA256:
        sys.exit("Checksum mismatch: the file is corrupt or the release changed.")
    with py7zr.SevenZipFile(archive) as z:
        z.extractall(RAW)
    print("Raw data ready.")


if __name__ == "__main__":
    ingest()
