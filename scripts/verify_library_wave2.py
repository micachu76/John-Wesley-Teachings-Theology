#!/usr/bin/env python3
"""Verify Wave 2 of the public-domain John Wesley library."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NT = ROOT / "nt-notes"
TR = ROOT / "treatises"

BOOKS = [
    ("01-matthew", 28),
    ("02-mark", 16),
    ("03-luke", 24),
    ("04-john", 21),
    ("05-acts", 28),
    ("06-romans", 16),
    ("07-1-corinthians", 16),
    ("08-2-corinthians", 13),
    ("09-galatians", 6),
    ("10-ephesians", 6),
    ("11-philippians", 4),
    ("12-colossians", 4),
    ("13-1-thessalonians", 5),
    ("14-2-thessalonians", 3),
    ("15-1-timothy", 6),
    ("16-2-timothy", 4),
    ("17-titus", 3),
    ("18-philemon", 1),
    ("19-hebrews", 13),
    ("20-james", 5),
    ("21-1-peter", 5),
    ("22-2-peter", 3),
    ("23-1-john", 5),
    ("24-2-john", 1),
    ("25-3-john", 1),
    ("26-jude", 1),
    ("27-revelation", 22),
]

TREATISES = [
    "a-plain-account-of-christian-perfection.md",
    "the-character-of-a-methodist.md",
    "general-rules-of-the-united-societies.md",
    "articles-of-religion-1784.md",
    "an-earnest-appeal-to-men-of-reason-and-religion.md",
    "the-principles-of-a-methodist.md",
    "advice-to-the-people-called-methodists.md",
    "a-letter-to-a-roman-catholic.md",
    "thoughts-upon-slavery.md",
]

HTML_TAG = re.compile(r"</?[A-Za-z][^>]*>")
MD_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
REQUIRED_NT_META = ("Book:", "Chapter:", "Edition:", "Source URL:")
REQUIRED_TR_META = (
    "Title:",
    "Author:",
    "Year:",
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


def check_markdown_file(path: Path, errors: list[str], required_meta: tuple[str, ...] | None = None) -> str | None:
    text = read_utf8(path, errors)
    if text is None:
        return None
    rel = path.relative_to(ROOT)
    if HTML_TAG.search(text):
        fail(errors, f"{rel} contains leftover HTML/XML tags")
    body = body_after_front_matter(text).strip()
    if len(body) < 80:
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


def main() -> int:
    errors: list[str] = []

    preface = NT / "00-preface.md"
    if not preface.exists():
        fail(errors, "missing nt-notes/00-preface.md")
    else:
        text = check_markdown_file(preface, errors, REQUIRED_NT_META)
        if text:
            check_links(preface, text, errors)

    chapter_count = 0
    for folder, expected in BOOKS:
        book_dir = NT / folder
        if not book_dir.is_dir():
            fail(errors, f"missing book directory nt-notes/{folder}")
            continue
        intro = book_dir / "00-introduction.md"
        if intro.exists():
            text = check_markdown_file(intro, errors, REQUIRED_NT_META)
            if text:
                check_links(intro, text, errors)
        for num in range(1, expected + 1):
            chapter = book_dir / f"{num:02d}.md"
            if not chapter.exists():
                fail(errors, f"missing {chapter.relative_to(ROOT)}")
                continue
            chapter_count += 1
            text = check_markdown_file(chapter, errors, REQUIRED_NT_META)
            if text:
                check_links(chapter, text, errors)
        extras = [
            p.name
            for p in book_dir.glob("*.md")
            if p.name not in {"00-introduction.md"}
            and not re.fullmatch(r"\d{2}\.md", p.name)
        ]
        if extras:
            fail(errors, f"unexpected files in nt-notes/{folder}: {extras}")

    if chapter_count != 260:
        fail(errors, f"expected 260 chapter files, found {chapter_count}")

    nt_index = NT / "INDEX.md"
    if not nt_index.exists():
        fail(errors, "missing nt-notes/INDEX.md")
    else:
        text = check_markdown_file(nt_index, errors)
        if text:
            check_links(nt_index, text, errors)
            for folder, _expected in BOOKS:
                if f"{folder}/01.md" not in text:
                    fail(errors, f"nt-notes/INDEX.md does not link {folder}")

    for name in TREATISES:
        path = TR / name
        if not path.exists():
            fail(errors, f"missing treatises/{name}")
            continue
        text = check_markdown_file(path, errors, REQUIRED_TR_META)
        if text:
            check_links(path, text, errors)

    tr_index = TR / "INDEX.md"
    if not tr_index.exists():
        fail(errors, "missing treatises/INDEX.md")
    else:
        text = check_markdown_file(tr_index, errors)
        if text:
            check_links(tr_index, text, errors)
            for name in TREATISES:
                if name not in text:
                    fail(errors, f"treatises/INDEX.md does not link {name}")

    for extra in (ROOT / "PROVENANCE.md", ROOT / "LIBRARY_GUIDE.md"):
        if not extra.exists():
            fail(errors, f"missing {extra.name}")
        else:
            text = check_markdown_file(extra, errors)
            if text:
                check_links(extra, text, errors)

    if errors:
        print("Wave 2 verification FAILED:")
        for item in errors:
            print(f"  - {item}")
        return 1

    print("Wave 2 verification passed.")
    print("  Preface: 1")
    print("  NT books: 27")
    print("  NT chapters: 260")
    print(f"  Treatises: {len(TREATISES)}")
    print("  UTF-8, no leftover HTML/XML tags, non-empty files, internal links resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
