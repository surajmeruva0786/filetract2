"""Stage a runnable local v0.1 bundle from verified project assets."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "artifacts/day8/test.json",
    "artifacts/day8/test_pages.jsonl",
    "artifacts/day8/failure-cases.json",
    "artifacts/day9/test.json",
    "artifacts/day9/tests.txt",
    "artifacts/day9/packages.txt",
)
ASSET_PATHS = ("artifacts/day5/selected.pt", ".tessdata/eng.traineddata")


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def stage(destination: Path) -> None:
    config = json.loads((ROOT / "configs/day6.json").read_text(encoding="utf-8"))
    expected = (config["model"]["sha256"], config["ocr"]["english_model_sha256"])
    source_files = [ROOT / name for name in (*FILES, *ASSET_PATHS)]
    for path, checksum in zip(ASSET_PATHS, expected, strict=True):
        if digest(ROOT / path) != checksum:
            raise ValueError(f"Release asset does not match the frozen configuration: {path}")
    manifest_hash = digest(ROOT / "artifacts/day2/test_pages.jsonl")
    config_hash = digest(ROOT / "configs/day6.json")
    for day in ("day8", "day9"):
        evidence = json.loads((ROOT / f"artifacts/{day}/test.json").read_text(encoding="utf-8"))
        if evidence["manifest_sha256"] != manifest_hash or evidence["config_sha256"] != config_hash:
            raise ValueError(f"{day} benchmark does not match the bundled manifest and configuration")
    if digest(ROOT / "artifacts/day8/test_pages.jsonl") != manifest_hash:
        raise ValueError("Archived test manifest does not match the dataset")

    for pattern in ("*.md", "requirements-*.txt", "configs/*.json", "filetract/workspace/*"):
        source_files.extend(ROOT.glob(pattern))
    for directory in ("filetract", "ml", "scripts", "tests"):
        source_files.extend((ROOT / directory).rglob("*.py"))
    source_files.append(ROOT / ".gitignore")
    for source in source_files:
        if not source.is_file():
            raise FileNotFoundError(source)

    destination.mkdir(parents=True)
    for source in source_files:
        target = destination / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    shutil.copytree(ROOT / "artifacts/day2", destination / "artifacts/day2")
    (destination / "SHA256SUMS.txt").write_text(
        "".join(f"{checksum}  {path}\n" for path, checksum in zip(ASSET_PATHS, expected, strict=True)),
        encoding="utf-8",
    )
    print(f"Staged local release at {destination.resolve()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/day10/filetract-v0.1")
    args = parser.parse_args()
    stage(args.output)
