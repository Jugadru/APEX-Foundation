"""Install the pinned vehicle staging project in a new, isolated directory."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import shutil
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

PACKAGE = "APEX_FOUNDATION_ASSETS_STAGING_REV1.zip"
URL = (
    "https://github.com/Jugadru/apex-asset-factory/releases/download/"
    f"staging-foundation-rev1/{PACKAGE}"
)
SIZE = 4_839_601
SHA256 = "7361c1b21e3825366d97c5221df253284c84fe2f80d20d0be327f9847f6397da"
MANIFEST_SHA256 = "880d76f8582a90e098e7ecd31701a1bc9ed1d5c5739615504753d11a11b05ab3"
SOURCE = "e99d92c9f561fb85a4a1cfbd17fcb31deb50521b"
REPOSITORY = Path(__file__).resolve().parents[1]


def verify(data: bytes, expected: str, label: str) -> None:
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"SHA-256 divergente em {label}")


def install(bundle: bytes, target: Path) -> None:
    target = target.parent.resolve() / target.name
    if target.is_relative_to(REPOSITORY) or target == target.parent:
        raise ValueError("Use um diretório de staging novo fora do checkout")
    verify(bundle, SHA256, PACKAGE)
    with ZipFile(io.BytesIO(bundle)) as archive:
        manifest_bytes = archive.read("manifest.json")
        verify(manifest_bytes, MANIFEST_SHA256, "manifest.json")
        manifest = json.loads(manifest_bytes)
        if (
            manifest["source_revision"] != SOURCE
            or manifest["promotion"] != "BLOCKED"
            or manifest["package_id"] != "apex-foundation-vehicle-staging-rev1"
            or len(manifest["assets"]) != 6
        ):
            raise ValueError("Manifesto incompatível com staging REV1")

        files = {
            "manifest.json": manifest_bytes,
            "project.godot": archive.read("project.godot"),
            "verify_assets.gd": archive.read("verify_assets.gd"),
        }
        for asset in manifest["assets"]:
            path = asset["path"]
            if (
                path != f"assets/{asset['id']}/asset.glb"
                or not asset["id"].replace("_", "").isalnum()
                or path in files
                or asset["license"] != "ORIGINAL"
                or asset["status"] != "STAGING_ONLY"
            ):
                raise ValueError(f"Asset fora do contrato de staging: {path}")
            glb = archive.read(path)
            verify(glb, asset["sha256"], path)
            if len(glb) != asset["bytes"]:
                raise ValueError(f"Tamanho divergente em {path}")
            files[path] = glb
            files[f"{path}.import"] = archive.read(f"{path}.import")

    with tempfile.TemporaryDirectory(prefix=".apex-staging-", dir=target.parent) as temp:
        prepared = Path(temp) / "project"
        for path, data in files.items():
            output = prepared / path
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(data)
        # Reserve the name exclusively before moving the prepared project contents.
        target.mkdir()
        try:
            for entry in prepared.iterdir():
                entry.rename(target / entry.name)
        except OSError:
            shutil.rmtree(target)
            raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="New project directory outside the checkout")
    parser.add_argument("--bundle", type=Path, help="Use a local copy of the pinned ZIP")
    args = parser.parse_args()
    try:
        if args.bundle is None:
            with urlopen(URL, timeout=60) as response:
                bundle = response.read(SIZE + 1)
        else:
            with args.bundle.open("rb") as source:
                bundle = source.read(SIZE + 1)
        if len(bundle) != SIZE:
            raise ValueError(f"Tamanho divergente em {PACKAGE}")
        install(bundle, args.target)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"STAGING_ONLY {args.target.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
