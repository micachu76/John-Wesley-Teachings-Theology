#!/usr/bin/env python3
"""Verify Wave 3 of the public-domain John Wesley library."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

HTML_TAG = re.compile(r"</?[A-Za-z][^>]*>")
MD_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

HYMN_SECTIONS = [
    "hymns/01-part-i-introductory/01-exhorting-sinners-to-return-to-god.md",
    "hymns/01-part-i-introductory/02-the-pleasantness-of-religion.md",
    "hymns/01-part-i-introductory/03-the-goodness-of-god.md",
    "hymns/01-part-i-introductory/04-death.md",
    "hymns/01-part-i-introductory/05-judgment.md",
    "hymns/01-part-i-introductory/06-heaven.md",
    "hymns/01-part-i-introductory/07-hell.md",
    "hymns/01-part-i-introductory/08-praying-for-a-blessing.md",
    "hymns/02-part-ii-convincing/01-describing-formal-religion.md",
    "hymns/02-part-ii-convincing/02-describing-inward-religion.md",
    "hymns/03-part-iii-repentance/01-praying-for-repentance.md",
    "hymns/03-part-iii-repentance/02-mourners-convinced-of-sin.md",
    "hymns/03-part-iii-repentance/03-convinced-of-backsliding.md",
    "hymns/03-part-iii-repentance/04-backsliders-recovered.md",
    "hymns/04-part-iv-believers/01-believers-rejoicing.md",
    "hymns/04-part-iv-believers/02-fighting.md",
    "hymns/04-part-iv-believers/03-praying.md",
    "hymns/04-part-iv-believers/04-watching.md",
    "hymns/04-part-iv-believers/05-working.md",
    "hymns/04-part-iv-believers/06-suffering.md",
    "hymns/04-part-iv-believers/07-seeking-for-full-redemption.md",
    "hymns/04-part-iv-believers/08-saved.md",
    "hymns/04-part-iv-believers/09-interceding-for-the-world.md",
    "hymns/05-part-v-society/01-for-the-society-meeting.md",
    "hymns/05-part-v-society/02-giving-thanks.md",
    "hymns/05-part-v-society/03-praying.md",
]

JOURNAL_FILES = [
    "journal/00-prefaces.md",
    "journal/01-number-i-1735-1738-georgia.md",
    "journal/02-number-ii-1738-aldersgate.md",
    "journal/03-number-iii-1738-1739.md",
    "journal/04-number-iv-1739-1741.md",
    "journal/05-number-v-1741-1743.md",
    "journal/06-number-vi-1743-1746.md",
    "journal/07-number-vii-1746-1749.md",
    "journal/08-number-viii.md",
    "journal/09-number-ix.md",
    "journal/10-number-x.md",
    "journal/11-number-xi.md",
    "journal/12-number-xii-1760-1762.md",
    "journal/13-number-xiii-1762-1765.md",
    "journal/14-number-xiv-1765-1768.md",
    "journal/15-number-xv-1768-1770.md",
    "journal/16-number-xvi-1770-1773.md",
    "journal/17-number-xvii-1773-1776.md",
    "journal/18-number-xviii-1776-1779.md",
    "journal/19-number-xix-1779-1782.md",
    "journal/20-number-xx-1782-1786.md",
    "journal/21-number-xxi-1786-1790.md",
    "journal/22-will-and-deed-of-declaration.md",
]

HERITAGE_FILES = [
    "heritage/fletcher-checks/01-first-check.md",
    "heritage/fletcher-checks/02-second-check.md",
    "heritage/fletcher-checks/03-third-check.md",
    "heritage/fletcher-checks/04-fourth-check.md",
    "heritage/fletcher-checks/05-fifth-check-part-1.md",
    "heritage/fletcher-checks/06-fifth-check-part-2.md",
    "heritage/watson-institutes/00-prefaces.md",
    "heritage/watson-institutes/01-evidences.md",
    "heritage/watson-institutes/02-doctrines.md",
    "heritage/watson-institutes/03-morals.md",
    "heritage/watson-institutes/04-institutions.md",
    "heritage/pope-compendium/volume-01.md",
    "heritage/pope-compendium/volume-02.md",
    "heritage/pope-compendium/volume-03.md",
]

REQUIRED_META = (
    "Title:",
    "Author:",
    "Edition:",
    "Source URL:",
    "Public-Domain Basis:",
)


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def read_utf8(path: Path, errors: list[str]) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        fail(errors, f"{path.relative_to(ROOT)} is not valid UTF-8")
        return None


def body_after_front_matter(text: str) -> str:
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            return parts[2]
    return text


def check_markdown_file(
    path: Path,
    errors: list[str],
    required_meta: tuple[str, ...] | None = None,
    min_body: int = 80,
) -> str | None:
    text = read_utf8(path, errors)
    if text is None:
        return None
    rel = path.relative_to(ROOT)
    if HTML_TAG.search(text):
        fail(errors, f"{rel} contains leftover HTML/XML tags")
    body = body_after_front_matter(text).strip()
    if len(body) < min_body:
        fail(errors, f"{rel} is empty or too short")
    if required_meta:
        header = text.split("---", 2)[1] if text.startswith("---") else ""
        for key in required_meta:
            if key not in header:
                fail(errors, f"{rel} missing metadata field {key}")
    return text


def check_links(path: Path, text: str, errors: list[str]) -> None:
    for target in MD_LINK.findall(text):
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        clean = target.split("#", 1)[0]
        if not clean:
            continue
        dest = (path.parent / clean).resolve()
        if not dest.exists():
            fail(errors, f"{path.relative_to(ROOT)} has unresolved link {target}")


def check_tree(folder: Path, errors: list[str], required_meta: tuple[str, ...] | None = None) -> int:
    count = 0
    for path in sorted(folder.rglob("*.md")):
        count += 1
        text = check_markdown_file(path, errors, required_meta if path.name != "INDEX.md" else None)
        if text:
            check_links(path, text, errors)
    return count


def main() -> int:
    errors: list[str] = []

    preface = ROOT / "hymns" / "00-preface.md"
    if not preface.exists():
        fail(errors, "missing hymns/00-preface.md")
    else:
        text = check_markdown_file(preface, errors, REQUIRED_META)
        if text:
            check_links(preface, text, errors)
            if "little body of experimental and practical divinity" not in text:
                fail(errors, "hymn preface is missing Wesley’s description of the Collection")

    hymn_numbers: set[int] = set()
    for rel in HYMN_SECTIONS:
        path = ROOT / rel
        if not path.exists():
            fail(errors, f"missing {rel}")
            continue
        text = check_markdown_file(path, errors, REQUIRED_META, min_body=200)
        if text:
            check_links(path, text, errors)
            hymn_numbers.update(int(n) for n in re.findall(r"^## Hymn (\d+)\s*$", text, re.M))
    if hymn_numbers != set(range(1, 526)):
        missing = sorted(set(range(1, 526)) - hymn_numbers)
        extra = sorted(hymn_numbers - set(range(1, 526)))
        fail(errors, f"hymn coverage mismatch; missing {missing[:12]} extra {extra[:12]}")

    hymn_index = ROOT / "hymns" / "INDEX.md"
    if not hymn_index.exists():
        fail(errors, "missing hymns/INDEX.md")
    else:
        text = check_markdown_file(hymn_index, errors)
        if text:
            check_links(hymn_index, text, errors)

    for rel in JOURNAL_FILES:
        path = ROOT / rel
        if not path.exists():
            fail(errors, f"missing {rel}")
            continue
        text = check_markdown_file(path, errors, REQUIRED_META, min_body=400)
        if text:
            check_links(path, text, errors)
    aldersgate = ROOT / "journal" / "02-number-ii-1738-aldersgate.md"
    if aldersgate.exists():
        text = aldersgate.read_text(encoding="utf-8")
        if "strangely warmed" not in text or "Aldersgate" not in text:
            fail(errors, "Aldersgate account missing from journal Number II")

    journal_index = ROOT / "journal" / "INDEX.md"
    if not journal_index.exists():
        fail(errors, "missing journal/INDEX.md")
    else:
        text = check_markdown_file(journal_index, errors)
        if text:
            check_links(journal_index, text, errors)
            for needle in ("Holy Club", "Georgia", "Aldersgate", "Bristol"):
                if needle not in text:
                    fail(errors, f"journal/INDEX.md missing milestone {needle}")

    letter_files = sorted((ROOT / "letters").glob("[0-9]*.md"))
    if len(letter_files) != 923:
        fail(errors, f"expected 923 letter files, found {len(letter_files)}")
    seen = set()
    for path in letter_files:
        text = check_markdown_file(path, errors, REQUIRED_META + ("Letter:", "Recipient:"), min_body=40)
        if text:
            check_links(path, text, errors)
        seen.add(int(path.name[:4]))
    if seen != set(range(1, 924)):
        fail(errors, "letter numbering is not the complete range 1–923")

    letter_index = ROOT / "letters" / "INDEX.md"
    if not letter_index.exists():
        fail(errors, "missing letters/INDEX.md")
    else:
        text = check_markdown_file(letter_index, errors)
        if text:
            check_links(letter_index, text, errors)

    for rel in HERITAGE_FILES:
        path = ROOT / rel
        if not path.exists():
            fail(errors, f"missing {rel}")
            continue
        text = check_markdown_file(path, errors, REQUIRED_META, min_body=400)
        if text:
            check_links(path, text, errors)

    heritage_index = ROOT / "heritage" / "INDEX.md"
    if not heritage_index.exists():
        fail(errors, "missing heritage/INDEX.md")
    else:
        text = check_markdown_file(heritage_index, errors)
        if text:
            check_links(heritage_index, text, errors)

    for extra in (
        ROOT / "README.md",
        ROOT / "PROVENANCE.md",
        ROOT / "LIBRARY_GUIDE.md",
    ):
        if not extra.exists():
            fail(errors, f"missing {extra.name}")
            continue
        text = check_markdown_file(extra, errors, min_body=200)
        if text:
            check_links(extra, text, errors)

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for needle in (
        "sermons/",
        "nt-notes/",
        "treatises/",
        "hymns/",
        "journal/",
        "letters/",
        "heritage/",
        "index/",
        "PROVENANCE.md",
    ):
        if needle not in readme:
            fail(errors, f"README.md does not link or name {needle}")

    provenance = (ROOT / "PROVENANCE.md").read_text(encoding="utf-8")
    for needle in ("Wave 1", "Wave 2", "Wave 3", "US public-domain basis"):
        if needle not in provenance:
            fail(errors, f"PROVENANCE.md missing {needle}")

    if errors:
        print("Wave 3 verification FAILED:")
        for item in errors:
            print(f"  - {item}")
        return 1

    print("Wave 3 verification passed.")
    print("  Hymns: 525 in 26 sections, plus Preface")
    print(f"  Journal files: {len(JOURNAL_FILES)}")
    print("  Letters: 923")
    print(f"  Heritage files: {len(HERITAGE_FILES)}")
    print("  UTF-8, no leftover HTML/XML tags, non-empty files, internal links resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
