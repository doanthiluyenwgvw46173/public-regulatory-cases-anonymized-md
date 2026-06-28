#!/usr/bin/env python3
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

REQUIRED_FIELDS = [
    "id",
    "title",
    "source_site",
    "source_url",
    "source_list_url",
    "collected_at",
    "published_at",
    "document_no",
    "category",
    "domain",
    "penalty_agency",
    "party_type",
    "penalty_type",
    "keywords",
    "cleaned",
    "anonymized",
    "anonymization_scope",
]


def extract_front_matter(text: str) -> str:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        raise ValueError("missing YAML Front Matter")
    return match.group(1)


def validate_file(path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    try:
        front_matter = extract_front_matter(text)
    except ValueError as exc:
        return [f"{path.name}: {exc}"]

    for field in REQUIRED_FIELDS:
        if not re.search(rf"^{re.escape(field)}:", front_matter, re.M):
            errors.append(f"{path.name}: missing field {field}")

    if not re.search(r"^cleaned:\s*true\s*$", front_matter, re.M):
        errors.append(f"{path.name}: cleaned must be true")
    if not re.search(r"^anonymized:\s*true\s*$", front_matter, re.M):
        errors.append(f"{path.name}: anonymized must be true")
    if "source_url: \"https://cfws.samr.gov.cn/detail.html?docid=" not in front_matter:
        errors.append(f"{path.name}: source_url must be a cfws detail URL")
    if "## 五、脱敏说明" not in text:
        errors.append(f"{path.name}: missing anonymization explanation section")
    return errors


def main() -> int:
    files = sorted(DATA_DIR.glob("*.md"))
    errors: list[str] = []

    if len(files) < 10:
        errors.append(f"expected at least 10 data files, got {len(files)}")

    for path in files:
        errors.extend(validate_file(path))

    if errors:
        print("FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"OK: {len(files)} Markdown data files validated")
    return 0


if __name__ == "__main__":
    sys.exit(main())

