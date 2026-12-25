"""Fetch and verify the article, behavioral scripts and Dryad metadata. No fitting."""

import argparse
import hashlib
import json
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / ".local" / "sources"
ZIP = "cannonBehavData_forDryad.zip"
ARCHIVE_MD5 = "235fad11706c1b93c7a12b55fcde5757"
SIZE = 1_337_958
ARCHIVE_SHA = "62ab36d9dc0c223be0d7cfaf852c0559f77b172f9f8d7636cc022745f53187e6"
ZENODO = "https://zenodo.org/records/5034463/files/" + ZIP + "?download=1"
COMMIT = "ed500ff28129c7d9a021fe167782bc07ebf7c23d"
REPO = "learning-memory-and-decision-lab/NassarBrucknerFrank_eLife_2019"
ARTICLE = "https://raw.githubusercontent.com/elifesciences/elife-article-xml/master/articles/elife-46975-v2.xml"
ARTICLE_SHA = "81013f183e820c6d9345fc23ce50bca58cb3775c18cdf95dc8a1de3dee5b8584"
FILES = "https://datadryad.org/api/v2/versions/43267/files?per_page=100"
SCRIPTS = {
    "nassarBrucknerFrank2019_analysis.m": "89469e629a20f4f99b0feed60ac3dc2dfd1e56bf73ce75de7af195b9bfc2a0a5",
    "helperFunctions/meanCentX.m": "becac13a59f3f1b531d120492301be74331702e3e8e35e3205069840a0a61ea8",
    "helperFunctions/getTrialVarsFromPEs_cannon.m": "f829b6584bfb8520dbfe904c7adef1d7243700d9a73e5731bde18131127fedf6",
    "helperFunctions/fittingCircularModels/fitLinearModWCircErrs.m": "4b5d33f809a5ab09297c84ef9c4ce4a598721923b22795d0d0f4ce2a71d77f77",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def source(name, url, digest=None):
    path = CACHE / name
    if path.exists():
        contents = path.read_bytes()
    else:
        with urllib.request.urlopen(url, timeout=40) as response:
            contents = response.read(2_000_001)
        require(len(contents) <= 2_000_000, f"Unexpected file size for {name}")
    if digest:
        require(
            hashlib.sha256(contents).hexdigest() == digest, f"Changed source {name}"
        )
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(contents)
    return contents


def verify_sources():
    root = ET.fromstring(source("article.xml", ARTICLE, ARTICLE_SHA))
    require(
        root.findtext("./front/article-meta/article-id[@pub-id-type='doi']")
        == "10.7554/eLife.46975",
        "Wrong article DOI",
    )
    require(root.find(".//fig[@id='fig2']/caption") is not None, "No Figure 2")
    for name, digest in SCRIPTS.items():
        source(
            "authors/" + name,
            f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{name}",
            digest,
        )
    listing = json.loads(source("files.json", FILES))["_embedded"]["stash:files"]
    entries = [entry for entry in listing if entry["path"] == ZIP]
    require(len(entries) == 1, "Missing or duplicate behavioral entry")
    entry = entries[0]
    require(
        entry["size"] == SIZE
        and entry["digestType"] == "md5"
        and entry["digest"] == ARCHIVE_MD5
        and entry["_links"]["self"]["href"] == "/api/v2/files/154749",
        "Changed archive metadata",
    )
    print("PASS  Article, Figure 2, four MATLAB sources and Dryad file metadata")


def verify_zip(path):
    require(path.is_file(), f"Missing original {ZIP}. Obtain file 154749 from Dryad.")
    require(path.stat().st_size == SIZE, "Wrong file size")
    data = path.read_bytes()
    require(
        hashlib.md5(data, usedforsecurity=False).hexdigest() == ARCHIVE_MD5,
        "Dryad digest mismatch",
    )
    require(hashlib.sha256(data).hexdigest() == ARCHIVE_SHA, "SHA-256 mismatch")
    with zipfile.ZipFile(path) as archive:
        require(archive.testzip() is None, "Damaged archive")
    print(
        "PASS  Dryad MD5 and ZIP integrity. Archive SHA-256",
        hashlib.sha256(data).hexdigest(),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--download",
        action="store_true",
        help="Fetch only the behavioral ZIP from Zenodo if missing",
    )
    parser.add_argument("--metadata-only", action="store_true")
    parser.add_argument("--archive", type=Path, default=ROOT / "setup-local" / ZIP)
    args = parser.parse_args()
    try:
        verify_sources()
        if not args.metadata_only:
            if args.download and not args.archive.exists():
                with urllib.request.urlopen(ZENODO, timeout=90) as response:
                    data = response.read(SIZE + 1)
                require(
                    hashlib.sha256(data).hexdigest() == ARCHIVE_SHA,
                    "Unexpected mirror content",
                )
                args.archive.parent.mkdir(exist_ok=True, parents=True)
                with args.archive.open("xb") as target:
                    target.write(data)
            verify_zip(args.archive)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError) as error:
        raise SystemExit(f"BLOCKED  {error}")
