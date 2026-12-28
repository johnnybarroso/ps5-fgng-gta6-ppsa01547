#!/usr/bin/env python3
"""Generate a validated FGNG release payload catalog from GitHub release metadata."""

import argparse
import hashlib
import json
import os
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

REQUIRED_FIELDS = [
    "id", "name", "filename", "url", "version", "last_update",
    "description", "category", "checksum", "author", "source", "details_url",
]
REPOSITORY = "https://github.com/johnnybarroso/ps5-fgng-gta6-ppsa01547"
DESCRIPTION = (
    "Unofficial community integration of FGNG for GTA VI, "
    "combining the upstream multi-version profile architecture "
    "with the LSFG4 backend. Includes MOTION, FSR3 and LOSSLESS "
    "(LSFG4). LOSSLESS requires a user-generated lsfg4.ngp pack "
    "at /data/ps5-fg-ng/lsfg4.ngp."
)
AUTHOR = (
    "Community integration: Johnny Eugênio (@johnnybarroso). "
    "Original FGNG and LSFG4: Swordpdf and bsk193. "
    "GTA VI multi-version architecture: jamesst20."
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("release_json", type=Path)
    parser.add_argument("output_json", type=Path)
    parser.add_argument("--download-dir", type=Path)
    args = parser.parse_args()

    release = json.loads(args.release_json.read_text(encoding="utf-8"))
    assets = release.get("assets", [])
    elf_assets = [
        asset for asset in assets
        if asset.get("name", "").lower().endswith(".elf")
    ]
    if not elf_assets:
        raise SystemExit(
            f"No .elf asset found on release {release.get('tag_name')}; "
            "refusing to generate an empty catalog."
        )

    if any(asset.get("name") == "payloads.json" for asset in assets):
        if os.environ.get("ALLOW_REPLACE", "false").lower() != "true":
            raise SystemExit(
                "payloads.json already exists on this release. Refusing to overwrite it; "
                "use workflow_dispatch with replace_existing=true after reviewing the target release."
            )

    published_at = release.get("published_at") or release.get("created_at") or ""
    try:
        last_update = datetime.fromisoformat(
            published_at.replace("Z", "+00:00")
        ).astimezone(timezone.utc).date().isoformat()
    except ValueError:
        raise SystemExit("Release has no valid published_at or created_at timestamp.")

    payloads = []
    for asset in elf_assets:
        filename = asset.get("name", "")
        if not filename:
            raise SystemExit("Release contains an ELF asset without a filename.")

        download_url = asset.get("browser_download_url", "")
        parsed_url = urlparse(download_url)
        if parsed_url.scheme != "https" or parsed_url.hostname != "github.com":
            raise SystemExit(
                f"Payload URL must be a public HTTPS GitHub release asset: {download_url}"
            )

        request = urllib.request.Request(
            download_url,
            headers={"User-Agent": "FGNG-release-catalog/1.0"},
        )
        digest = hashlib.sha256()
        total_bytes = 0
        local_path = None
        if args.download_dir:
            args.download_dir.mkdir(parents=True, exist_ok=True)
            local_path = args.download_dir / filename

        output_stream = local_path.open("wb") if local_path else None
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    digest.update(chunk)
                    total_bytes += len(chunk)
                    if output_stream:
                        output_stream.write(chunk)
        finally:
            if output_stream:
                output_stream.close()

        checksum = digest.hexdigest()
        expected_digest = asset.get("digest")
        if expected_digest and expected_digest.lower() != f"sha256:{checksum}":
            raise SystemExit(
                f"Downloaded SHA-256 does not match GitHub asset digest for {filename}"
            )
        if asset.get("size") is not None and total_bytes != asset["size"]:
            raise SystemExit(f"Downloaded byte count does not match GitHub metadata for {filename}")
        if total_bytes <= 0:
            raise SystemExit(f"Downloaded asset is empty: {filename}")

        slug = re.sub(r"[^a-z0-9]+", "-", filename.lower()).strip("-")
        payloads.append({
            "id": f"fgng-gta6-{slug}",
            "name": "FGNG GTA VI Multi-Version + LSFG4",
            "filename": filename,
            "url": download_url,
            "version": release.get("tag_name", ""),
            "last_update": last_update,
            "description": DESCRIPTION,
            "category": "Gaming",
            "checksum": checksum,
            "author": AUTHOR,
            "source": REPOSITORY,
            "details_url": REPOSITORY + "#readme",
        })

    catalog = {
        "name": "FGNG GTA VI Community Payloads",
        "payloads": payloads,
    }
    args.output_json.write_text(
        json.dumps(catalog, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    parsed = json.loads(args.output_json.read_text(encoding="utf-8"))
    ids = []
    for item in parsed.get("payloads", []):
        missing = [field for field in REQUIRED_FIELDS if not item.get(field)]
        if missing:
            raise SystemExit(f"Missing required fields for {item.get('filename')}: {missing}")
        if not re.fullmatch(r"[0-9a-f]{64}", item["checksum"]):
            raise SystemExit(f"Invalid SHA-256 checksum for {item['filename']}")
        url = urlparse(item["url"])
        if url.scheme != "https" or url.hostname != "github.com":
            raise SystemExit(f"Invalid public download URL for {item['filename']}")
        ids.append(item["id"])

    if len(ids) != len(set(ids)):
        raise SystemExit("Duplicate payload IDs generated.")
    if not parsed["payloads"]:
        raise SystemExit("Refusing to generate an empty payload catalog.")
    if not args.output_json.read_bytes().endswith(b"\n"):
        raise SystemExit("payloads.json must end with a newline.")

    print(f"Generated and validated catalog with {len(payloads)} ELF payload(s).")
    for item in payloads:
        print(f"{item['filename']}: SHA-256 {item['checksum']}")


if __name__ == "__main__":
    main()
