#!/usr/bin/env python3
"""Verify the Wesley sermon corpus: counts, encoding, HTML leftovers, and links."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERMONS_DIR = ROOT / "sermons"
INDEX_DIR = ROOT / "index"

HTML_TAG_RE = re.compile(r"</?[A-Za-z][^>]*>")
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
EMPTY_MIN_WORDS = 1500


def fail(msg: str, errors: list[str]) -> None:
    errors.append(msg)
    print(f"FAIL: {msg}")


def main() -> int:
    errors: list[str] = []
    sermon_files = sorted(SERMONS_DIR.glob("[0-9][0-9][0-9]-*.md"))
    numbered = [p for p in sermon_files if not p.name.startswith("000-")]
    preface = SERMONS_DIR / "000-preface.md"

    if len(numbered) != 141:
        fail(f"expected 141 sermon files, found {len(numbered)}", errors)
    else:
        print("OK: 141 sermon files")

    if not preface.exists():
        fail("missing sermons/000-preface.md", errors)
    else:
        print("OK: preface present")

    expected_nums = set(range(1, 142))
    found_nums = set()
    for path in numbered:
        m = re.match(r"^(\d{3})-", path.name)
        if not m:
            fail(f"bad filename {path.name}", errors)
            continue
        found_nums.add(int(m.group(1)))
        raw = path.read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            fail(f"{path.name} is not valid UTF-8: {exc}", errors)
            continue
        if "\ufffd" in text:
            fail(f"{path.name} contains replacement characters", errors)
        if HTML_TAG_RE.search(text):
            tags = HTML_TAG_RE.findall(text)[:5]
            fail(f"{path.name} leftover HTML tags: {tags}", errors)
        words = re.findall(r"[A-Za-z0-9’']+", text)
        if len(words) < EMPTY_MIN_WORDS:
            fail(f"{path.name} looks empty/stub ({len(words)} words)", errors)
        for required in ("**Number:**", "**Title:**", "**Scripture:**", "**Source:**", "**Edition:**"):
            if required not in text:
                fail(f"{path.name} missing metadata field {required}", errors)
        if not text.lstrip().startswith("# Sermon "):
            fail(f"{path.name} missing sermon heading", errors)

    missing = sorted(expected_nums - found_nums)
    extra = sorted(found_nums - expected_nums)
    if missing:
        fail(f"missing sermon numbers: {missing}", errors)
    if extra:
        fail(f"unexpected sermon numbers: {extra}", errors)
    if not missing and not extra and len(found_nums) == 141:
        print("OK: sermon numbers 1–141 complete")

    catalog_path = INDEX_DIR / "sermon-catalog.json"
    if not catalog_path.exists():
        fail("missing index/sermon-catalog.json", errors)
        catalog = []
    else:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        if len(catalog) != 141:
            fail(f"catalog has {len(catalog)} entries, expected 141", errors)
        else:
            print("OK: catalog has 141 entries")
        required_keys = {
            "number", "title", "scripture", "scripture_book", "file",
            "word_count", "themes", "summary",
        }
        for entry in catalog:
            missing_keys = required_keys - set(entry)
            if missing_keys:
                fail(f"catalog #{entry.get('number')} missing {missing_keys}", errors)
            fpath = ROOT / entry["file"]
            if not fpath.exists():
                fail(f"catalog file missing: {entry['file']}", errors)
            if not entry.get("summary") or len(entry["summary"]) < 40:
                fail(f"catalog #{entry.get('number')} summary too short", errors)
            if not entry.get("themes"):
                fail(f"catalog #{entry.get('number')} has no themes", errors)

    required_indexes = [
        INDEX_DIR / "SERMON_INDEX.md",
        INDEX_DIR / "SCRIPTURE_INDEX.md",
        INDEX_DIR / "THEMES_INDEX.md",
        ROOT / "README.md",
    ]
    for path in required_indexes:
        if not path.exists():
            fail(f"missing {path.relative_to(ROOT)}", errors)
        else:
            print(f"OK: {path.relative_to(ROOT)}")

    # Internal markdown links
    md_files = [ROOT / "README.md", *INDEX_DIR.glob("*.md"), *SERMONS_DIR.glob("*.md")]
    broken = 0
    checked = 0
    for path in md_files:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for href in MD_LINK_RE.findall(text):
            if href.startswith(("http://", "https://", "mailto:")):
                continue
            target = href.split("#", 1)[0]
            if not target:
                continue
            resolved = (path.parent / target).resolve()
            checked += 1
            if not resolved.exists():
                broken += 1
                fail(f"broken link in {path.relative_to(ROOT)}: {href}", errors)
    if broken == 0:
        print(f"OK: {checked} internal Markdown links resolve")

    # leftover HTML in indexes/readme
    for path in [ROOT / "README.md", *INDEX_DIR.glob("*.md")]:
        if path.exists() and HTML_TAG_RE.search(path.read_text(encoding="utf-8")):
            fail(f"{path.relative_to(ROOT)} leftover HTML tags", errors)

    if errors:
        print(f"\n{len(errors)} verification error(s)")
        return 1
    print("\nAll verification checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
