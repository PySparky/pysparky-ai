"""Check MIT declarations in source, release workflows, and distributions."""

from __future__ import annotations

import argparse
import re
import tarfile
import zipfile
from email.parser import Parser
from pathlib import Path, PurePosixPath

import tomllib


def fail(message: str) -> None:
    raise SystemExit(f"License consistency check failed: {message}")


def normalize(text: str) -> str:
    return text.replace("\r\n", "\n").strip()


def check_metadata(text: str, artifact: str) -> None:
    metadata = Parser().parsestr(text)
    if metadata.get("License-Expression") != "MIT":
        fail(f"{artifact} must declare License-Expression: MIT")
    license_files = metadata.get_all("License-File", [])
    if not any(PurePosixPath(name).name.upper() == "LICENSE" for name in license_files):
        fail(f"{artifact} must declare LICENSE in License-File metadata")


def check_source(root: Path) -> str:
    license_path = root / "LICENSE"
    if not license_path.is_file():
        fail("LICENSE is missing")
    license_text = license_path.read_text(encoding="utf-8")
    for marker in (
        "MIT License",
        "Permission is hereby granted, free of charge",
        'THE SOFTWARE IS PROVIDED "AS IS"',
    ):
        if marker not in license_text:
            fail(f"LICENSE is missing MIT text marker {marker!r}")

    readme = (root / "README.md").read_text(encoding="utf-8")
    if "MIT License" not in readme or "[MIT License](LICENSE)" not in readme:
        fail("README.md must link to and identify the MIT License")

    with (root / "pyproject.toml").open("rb") as file:
        project = tomllib.load(file).get("project", {})
    if project.get("license") != "MIT":
        fail("pyproject.toml must declare project.license = 'MIT'")
    if "LICENSE" not in project.get("license-files", []):
        fail("pyproject.toml must include LICENSE in project.license-files")

    provenance = (root / "PROVENANCE.md").read_text(encoding="utf-8")
    if "CC0-1.0" not in provenance or "not a dependency" not in provenance:
        fail("PROVENANCE.md must preserve the legacy CC0 provenance")
    if "No source code, tests, examples, or" not in provenance:
        fail("PROVENANCE.md must record the clean-room implementation decision")

    for workflow_name in ("package.yml", "release-validation.yml"):
        workflow_path = root / ".github" / "workflows" / workflow_name
        if not workflow_path.is_file():
            fail(f".github/workflows/{workflow_name} is missing")
        workflow = workflow_path.read_text(encoding="utf-8")
        if "license_check_script: scripts/check_license_consistency.py" not in workflow:
            fail(f"{workflow_name} must invoke the MIT consistency check")
        if not re.search(
            r"uses:\s*PySparky/\.github/\.github/workflows/"
            r"python-package\.yml@[0-9a-f]{40}",
            workflow,
        ):
            fail(f"{workflow_name} must call the pinned PySparky package workflow")

    release_workflow = (
        root / ".github" / "workflows" / "release-validation.yml"
    ).read_text(encoding="utf-8")
    for marker in ("  push:", "    tags:", '      - "v*"', "  workflow_dispatch:"):
        if marker not in release_workflow:
            fail("release-validation.yml must run for version tags and manual dispatch")
    if "uv publish" in release_workflow or "id-token: write" in release_workflow:
        fail("release-validation.yml must validate artifacts without publishing")

    notices = (root / "THIRD-PARTY-NOTICES.md").read_text(encoding="utf-8")
    if "no third-party source code" not in notices.lower():
        fail("THIRD-PARTY-NOTICES.md must describe the initial material inventory")
    for marker in (
        "PySpark 3.5.8 (`spark` extra): Apache-2.0",
        "Transformers (`huggingface` extra): Apache-2.0",
        "PyTorch (`huggingface` extra): BSD 3-Clause terms",
        "github.com/apache/spark/blob/master/LICENSE",
        "github.com/huggingface/transformers/blob/main/LICENSE",
        "github.com/pytorch/pytorch/blob/main/LICENSE",
    ):
        if marker not in notices:
            fail(f"THIRD-PARTY-NOTICES.md is missing {marker!r}")
    return normalize(license_text)


def check_wheel(path: Path, license_text: str) -> None:
    with zipfile.ZipFile(path) as wheel:
        names = wheel.namelist()
        metadata_names = [
            name for name in names if name.endswith(".dist-info/METADATA")
        ]
        if len(metadata_names) != 1:
            fail(f"{path.name} must contain exactly one METADATA file")
        check_metadata(wheel.read(metadata_names[0]).decode("utf-8"), path.name)

        license_names = [
            name for name in names if PurePosixPath(name).name.upper() == "LICENSE"
        ]
        if not license_names:
            fail(f"{path.name} does not include LICENSE")
        if not any(
            normalize(wheel.read(name).decode("utf-8")) == license_text
            for name in license_names
        ):
            fail(f"{path.name} LICENSE differs from source LICENSE")


def check_sdist(path: Path, license_text: str) -> None:
    with tarfile.open(path, mode="r:gz") as source:
        members = source.getmembers()
        metadata_members = [
            member for member in members if member.name.endswith("/PKG-INFO")
        ]
        if len(metadata_members) != 1:
            fail(f"{path.name} must contain exactly one PKG-INFO file")
        metadata_file = source.extractfile(metadata_members[0])
        if metadata_file is None:
            fail(f"{path.name} PKG-INFO is not a regular file")
        check_metadata(metadata_file.read().decode("utf-8"), path.name)

        license_members = [
            member
            for member in members
            if member.isfile() and PurePosixPath(member.name).name.upper() == "LICENSE"
        ]
        if not license_members:
            fail(f"{path.name} does not include LICENSE")
        license_file = source.extractfile(license_members[0])
        if (
            license_file is None
            or normalize(license_file.read().decode("utf-8")) != license_text
        ):
            fail(f"{path.name} LICENSE differs from source LICENSE")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dist",
        type=Path,
        required=True,
        help="directory containing uv build artifacts",
    )
    args = parser.parse_args()
    license_text = check_source(Path.cwd())

    wheels = sorted(args.dist.glob("*.whl"))
    sdists = sorted(args.dist.glob("*.tar.gz"))
    if not wheels:
        fail(f"no wheel found in {args.dist}")
    if not sdists:
        fail(f"no source distribution found in {args.dist}")

    for wheel in wheels:
        check_wheel(wheel, license_text)
    for sdist in sdists:
        check_sdist(sdist, license_text)

    print(
        f"MIT consistency verified: source, {len(wheels)} wheel(s), "
        f"and {len(sdists)} source distribution(s)."
    )


if __name__ == "__main__":
    main()
