#!/usr/bin/env python3
"""Install the pinned Swagger UI distribution at build time, not at runtime."""

import base64
import hashlib
import io
import json
import sys
import tarfile
from pathlib import Path
from urllib.request import urlopen

VERSION = "5.36.0"
REGISTRY = "https://registry.npmjs.org/swagger-ui-dist"
ASSETS = ("swagger-ui-bundle.js", "swagger-ui.css", "LICENSE")
LIMIT = 20 * 1024 * 1024


def main(destination):
    with urlopen(f"{REGISTRY}/{VERSION}", timeout=45) as response:
        metadata = json.load(response)
    assert metadata["name"] == "swagger-ui-dist" and metadata["version"] == VERSION
    archive_url = f"{REGISTRY}/-/swagger-ui-dist-{VERSION}.tgz"
    assert metadata["dist"]["tarball"] == archive_url
    with urlopen(archive_url, timeout=90) as response:
        archive = response.read(LIMIT + 1)
    assert len(archive) <= LIMIT, "Unexpected archive size"
    integrity = "sha512-" + base64.b64encode(hashlib.sha512(archive).digest()).decode("ascii")
    assert integrity == metadata["dist"]["integrity"], "Swagger UI integrity mismatch"
    destination.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as package:
        for name in ASSETS:
            member = package.getmember(f"package/{name}")
            assert member.isfile() and member.size <= LIMIT
            with package.extractfile(member) as source:
                (destination / name).write_bytes(source.read())
    print(f"PASS swagger-ui-dist {VERSION}, registry integrity verified")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
