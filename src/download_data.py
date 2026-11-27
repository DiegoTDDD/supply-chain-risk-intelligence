"""Download the DataCo dataset from Mendeley Data and verify its checksum.

DataCo Smart Supply Chain for Big Data Analysis, Constante, Silva and Pereira (2019),
doi:10.17632/8gx2fvg2k6.5, CC BY 4.0. The file is public: no login or API key.

Usage:  python -m src.download_data [output_csv]
"""

from __future__ import annotations

import hashlib
import logging
import sys
import urllib.request
from pathlib import Path

log = logging.getLogger(__name__)
URL = (
    "https://data.mendeley.com/public-files/datasets/8gx2fvg2k6/files/"
    "72784be5-36d3-44fe-b75d-0edbf1999f65/file_downloaded"
)
SHA256 = "fa6d022ed437155e1a2f0378710602848703c8a7f203f7ff5d77805bf8480aa6"
DEFAULT_OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "DataCoSupplyChainDataset.csv"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def download(out: Path = DEFAULT_OUT, url: str = URL, expected: str = SHA256) -> Path:
    """Download to a temporary name, check the SHA-256, then rename. Skips a verified file."""
    if out.exists() and sha256(out) == expected:
        log.info("%s already present and verified", out)
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_name(out.name + ".part")
    # Mendeley answers 403 to urllib's default User-Agent.
    headers = {"User-Agent": "supply-chain-risk-intelligence/1.2"}
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=120) as response, open(part, "wb") as f:
        while block := response.read(1 << 20):
            f.write(block)
    actual = sha256(part)
    if actual != expected:
        part.unlink()
        raise ValueError(f"checksum mismatch: expected {expected}, got {actual}")
    part.replace(out)
    log.info("downloaded and verified %s", out)
    return out


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    download(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT)
