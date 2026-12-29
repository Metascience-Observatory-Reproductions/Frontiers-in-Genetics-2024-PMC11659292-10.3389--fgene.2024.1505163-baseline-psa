"""Download the published files that the figure scripts read into sources/.

They are the publisher's files, so they are not redistributed with this repository. They come from
the public PMC Open Access bucket (https://pmc-oa-opendata.s3.amazonaws.com, no account needed),
and each download is checked against the SHA-256 of the copy the scripts were written for. A file
that is already in sources/ is left alone. The figure scripts call fetch() themselves; to run it
on its own: python fetch_sources.py
"""
import hashlib
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARTICLE = "https://doi.org/10.3389/fgene.2024.1505163"
# (path in this repository, URL, member if the URL is a zip archive, SHA-256 of the file)
FILES = [
    ("sources/10.3389--fgene.2024.1505163.pdf",
     "https://pmc-oa-opendata.s3.amazonaws.com/PMC11659292.1/PMC11659292.1.pdf",
     None,
     "96bd11eee531e1d4b77276d45911dca3c1faff0d47e4bd8a4832f81b3afb9699"),
]


def fetch():
    for path, url, member, sha256 in FILES:
        target = HERE / path
        if target.exists():
            if hashlib.sha256(target.read_bytes()).hexdigest() != sha256:
                print(f"note: {path} is not the copy this script was written for; using it anyway",
                      file=sys.stderr)
            continue
        by_hand = f"Download it by hand from {url} or {ARTICLE} and save it as {path}."
        print(f"downloading {path} from {url}", file=sys.stderr)
        try:
            with urllib.request.urlopen(url, timeout=120) as response:
                data = response.read()
            if member:
                data = zipfile.ZipFile(io.BytesIO(data)).read(member)
        except (OSError, KeyError, zipfile.BadZipFile) as error:
            sys.exit(f"could not download {path}: {error}\n{by_hand}")
        if hashlib.sha256(data).hexdigest() != sha256:
            sys.exit(f"the file at {url} has changed since this script was written "
                     f"(SHA-256 mismatch), so it was not saved.\n{by_hand}")
        target.parent.mkdir(parents=True, exist_ok=True)
        part = target.with_name(target.name + ".part")
        part.write_bytes(data)
        part.replace(target)


if __name__ == "__main__":
    fetch()
