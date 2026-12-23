#!/usr/bin/env python3
"""Verify the public-domain Berean Standard Bible Markdown library."""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BSB = ROOT / "bible" / "bsb"
CACHE = ROOT / "scripts" / ".cache" / "bsb.txt"
SOURCE_SHA256 = "2ac3af1de52d4e68261cba91d85c320b7eadc6560e830d99e591767b8ff5ca96"

HTML_TAG = re.compile(r"</?[A-Za-z][^>]*>")
MD_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
VERSE_LINE = re.compile(r"^\*\*(\d+)\*\* (.*)$")
SOURCE_VERSE = re.compile(r"^(.+?) (\d+):(\d+)\t(.*)$")

BOOKS = [
    ("01-genesis", "Genesis", 50, 1533),
    ("02-exodus", "Exodus", 40, 1213),
    ("03-leviticus", "Leviticus", 27, 859),
    ("04-numbers", "Numbers", 36, 1288),
    ("05-deuteronomy", "Deuteronomy", 34, 959),
    ("06-joshua", "Joshua", 24, 658),
    ("07-judges", "Judges", 21, 618),
    ("08-ruth", "Ruth", 4, 85),
    ("09-1-samuel", "1 Samuel", 31, 810),
    ("10-2-samuel", "2 Samuel", 24, 695),
    ("11-1-kings", "1 Kings", 22, 816),
    ("12-2-kings", "2 Kings", 25, 719),
    ("13-1-chronicles", "1 Chronicles", 29, 942),
    ("14-2-chronicles", "2 Chronicles", 36, 822),
    ("15-ezra", "Ezra", 10, 280),
    ("16-nehemiah", "Nehemiah", 13, 406),
    ("17-esther", "Esther", 10, 167),
    ("18-job", "Job", 42, 1070),
    ("19-psalms", "Psalms", 150, 2461),
    ("20-proverbs", "Proverbs", 31, 915),
    ("21-ecclesiastes", "Ecclesiastes", 12, 222),
    ("22-song-of-solomon", "Song of Solomon", 8, 117),
    ("23-isaiah", "Isaiah", 66, 1292),
    ("24-jeremiah", "Jeremiah", 52, 1364),
    ("25-lamentations", "Lamentations", 5, 154),
    ("26-ezekiel", "Ezekiel", 48, 1273),
    ("27-daniel", "Daniel", 12, 357),
    ("28-hosea", "Hosea", 14, 197),
    ("29-joel", "Joel", 3, 73),
    ("30-amos", "Amos", 9, 146),
    ("31-obadiah", "Obadiah", 1, 21),
    ("32-jonah", "Jonah", 4, 48),
    ("33-micah", "Micah", 7, 105),
    ("34-nahum", "Nahum", 3, 47),
    ("35-habakkuk", "Habakkuk", 3, 56),
    ("36-zephaniah", "Zephaniah", 3, 53),
    ("37-haggai", "Haggai", 2, 38),
    ("38-zechariah", "Zechariah", 14, 211),
    ("39-malachi", "Malachi", 4, 55),
    ("40-matthew", "Matthew", 28, 1071),
    ("41-mark", "Mark", 16, 678),
    ("42-luke", "Luke", 24, 1151),
    ("43-john", "John", 21, 879),
    ("44-acts", "Acts", 28, 1007),
    ("45-romans", "Romans", 16, 433),
    ("46-1-corinthians", "1 Corinthians", 16, 437),
    ("47-2-corinthians", "2 Corinthians", 13, 257),
    ("48-galatians", "Galatians", 6, 149),
    ("49-ephesians", "Ephesians", 6, 155),
    ("50-philippians", "Philippians", 4, 104),
    ("51-colossians", "Colossians", 4, 95),
    ("52-1-thessalonians", "1 Thessalonians", 5, 89),
    ("53-2-thessalonians", "2 Thessalonians", 3, 47),
    ("54-1-timothy", "1 Timothy", 6, 113),
    ("55-2-timothy", "2 Timothy", 4, 83),
    ("56-titus", "Titus", 3, 46),
    ("57-philemon", "Philemon", 1, 25),
    ("58-hebrews", "Hebrews", 13, 303),
    ("59-james", "James", 5, 108),
    ("60-1-peter", "1 Peter", 5, 105),
    ("61-2-peter", "2 Peter", 3, 61),
    ("62-1-john", "1 John", 5, 105),
    ("63-2-john", "2 John", 1, 13),
    ("64-3-john", "3 John", 1, 14),
    ("65-jude", "Jude", 1, 25),
    ("66-revelation", "Revelation", 22, 404),
]

OMITTED_VERSES = {
    ("40-matthew", 17, 21),
    ("40-matthew", 18, 11),
    ("40-matthew", 23, 14),
    ("41-mark", 7, 16),
    ("41-mark", 9, 44),
    ("41-mark", 9, 46),
    ("41-mark", 11, 26),
    ("41-mark", 15, 28),
    ("42-luke", 17, 36),
    ("42-luke", 23, 17),
    ("43-john", 5, 4),
    ("44-acts", 8, 37),
    ("44-acts", 15, 34),
    ("44-acts", 24, 7),
    ("44-acts", 28, 29),
    ("45-romans", 16, 24),
}

EXPECTED_BOOKS = 66
EXPECTED_CHAPTERS = 1189
EXPECTED_VERSES = 31102


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def chapter_filename(chapter: int, chapter_count: int) -> str:
    width = 3 if chapter_count >= 100 else 2
    return f"{chapter:0{width}d}.md"


def read_utf8(path: Path, errors: list[str]) -> str | None:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        fail(errors, f"{path.relative_to(ROOT)} could not be read: {exc}")
        return None
    if not raw.strip():
        fail(errors, f"{path.relative_to(ROOT)} is empty")
        return None
    if raw.startswith(b"\xef\xbb\xbf"):
        fail(errors, f"{path.relative_to(ROOT)} has a UTF-8 BOM")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        fail(errors, f"{path.relative_to(ROOT)} is not valid UTF-8")
        return None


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


def parse_verses(text: str) -> list[tuple[int, str]]:
    verses: list[tuple[int, str]] = []
    body = text.split("---", 2)[2] if text.startswith("---") else text
    for line in body.splitlines():
        match = VERSE_LINE.match(line)
        if match:
            verses.append((int(match.group(1)), match.group(2)))
    return verses


def load_source(errors: list[str]) -> dict[tuple[str, int, int], str] | None:
    if not CACHE.exists():
        return None
    digest = hashlib.sha256(CACHE.read_bytes()).hexdigest()
    if digest != SOURCE_SHA256:
        fail(errors, f"cached BSB source SHA256 {digest} does not match {SOURCE_SHA256}")
        return None
    verses: dict[tuple[str, int, int], str] = {}
    text = CACHE.read_text(encoding="utf-8-sig")
    for line in text.splitlines()[3:]:
        match = SOURCE_VERSE.match(line)
        if not match:
            fail(errors, f"cached BSB source has an unparsed line: {line!r}")
            return None
        book, chapter, verse, body = match.groups()
        verses[(book, int(chapter), int(verse))] = body.strip()
    if len(verses) != EXPECTED_VERSES:
        fail(errors, f"cached BSB source has {len(verses)} verses; expected {EXPECTED_VERSES}")
    return verses


def main() -> int:
    errors: list[str] = []

    if not BSB.is_dir():
        fail(errors, "missing bible/bsb/")
        print("BSB verification FAILED:")
        for item in errors:
            print(f"  - {item}")
        return 1

    index = BSB / "INDEX.md"
    if not index.exists():
        fail(errors, "missing bible/bsb/INDEX.md")
        index_text = None
    else:
        index_text = read_utf8(index, errors)
        if index_text:
            check_links(index, index_text, errors)
            if HTML_TAG.search(index_text):
                fail(errors, "bible/bsb/INDEX.md contains leftover HTML/XML tags")

    source_verses = load_source(errors)
    chapter_files = 0
    verse_total = 0
    found_omitted: set[tuple[str, int, int]] = set()

    source_book_names = {
        "19-psalms": "Psalm",
    }

    for folder, display, expected_chapters, expected_verses in BOOKS:
        book_dir = BSB / folder
        if not book_dir.is_dir():
            fail(errors, f"missing book directory bible/bsb/{folder}")
            continue
        readme = book_dir / "README.md"
        if not readme.exists():
            fail(errors, f"missing bible/bsb/{folder}/README.md")
        else:
            readme_text = read_utf8(readme, errors)
            if readme_text:
                check_links(readme, readme_text, errors)
                if HTML_TAG.search(readme_text):
                    fail(errors, f"bible/bsb/{folder}/README.md contains leftover HTML/XML tags")
                if f"# {display}" not in readme_text:
                    fail(errors, f"bible/bsb/{folder}/README.md missing book heading")

        if index_text and f"{folder}/README.md" not in index_text:
            fail(errors, f"bible/bsb/INDEX.md does not link {folder}/README.md")

        book_verses = 0
        expected_names = {
            chapter_filename(chapter, expected_chapters)
            for chapter in range(1, expected_chapters + 1)
        }
        expected_names.add("README.md")
        actual_names = {path.name for path in book_dir.glob("*.md")}
        extras = sorted(actual_names - expected_names)
        missing = sorted(expected_names - actual_names)
        if extras:
            fail(errors, f"unexpected files in bible/bsb/{folder}: {extras}")
        if missing:
            fail(errors, f"missing files in bible/bsb/{folder}: {missing}")

        source_name = source_book_names.get(folder, display)
        for chapter in range(1, expected_chapters + 1):
            path = book_dir / chapter_filename(chapter, expected_chapters)
            if not path.exists():
                fail(errors, f"missing {path.relative_to(ROOT)}")
                continue
            chapter_files += 1
            text = read_utf8(path, errors)
            if text is None:
                continue
            rel = path.relative_to(ROOT)
            if HTML_TAG.search(text):
                fail(errors, f"{rel} contains leftover HTML/XML tags")
            if f"# {display} {chapter}" not in text:
                fail(errors, f"{rel} missing chapter heading")
            check_links(path, text, errors)
            verses = parse_verses(text)
            if not verses:
                fail(errors, f"{rel} has no verses")
                continue
            numbers = [number for number, _body in verses]
            if numbers != list(range(1, len(numbers) + 1)):
                fail(errors, f"{rel} verse numbering is not sequential from 1")
            if source_verses is not None:
                source_last = max(
                    (
                        verse
                        for book, src_chapter, verse in source_verses
                        if book == source_name and src_chapter == chapter
                    ),
                    default=0,
                )
                if source_last != len(verses):
                    fail(
                        errors,
                        f"{rel} has {len(verses)} verses; official source has {source_last}",
                    )
            for number, body in verses:
                key = (folder, chapter, number)
                source_body = None
                if source_verses is not None:
                    source_body = source_verses.get((source_name, chapter, number))
                    if source_body is None:
                        fail(errors, f"{rel} verse {number} is absent from the official source")
                if key in OMITTED_VERSES:
                    found_omitted.add(key)
                    if "left empty" not in body:
                        fail(errors, f"{rel} omitted verse {number} is not preserved")
                    if source_body not in (None, ""):
                        fail(errors, f"{rel} omitted verse {number} is not empty in the official source")
                elif not body.strip():
                    fail(errors, f"{rel} verse {number} is empty")
                elif source_body is not None and body != source_body:
                    fail(errors, f"{rel} verse {number} does not match the official BSB source")
            book_verses += len(verses)
            verse_total += len(verses)

        if book_verses != expected_verses:
            fail(
                errors,
                f"bible/bsb/{folder} has {book_verses} verses; expected {expected_verses}",
            )

    if len(BOOKS) != EXPECTED_BOOKS:
        fail(errors, f"internal book table has {len(BOOKS)} books")
    present_books = [path for path in BSB.iterdir() if path.is_dir()]
    if len(present_books) != EXPECTED_BOOKS:
        fail(errors, f"expected {EXPECTED_BOOKS} book folders, found {len(present_books)}")
    if chapter_files != EXPECTED_CHAPTERS:
        fail(errors, f"expected {EXPECTED_CHAPTERS} chapter files, found {chapter_files}")
    if verse_total != EXPECTED_VERSES:
        fail(errors, f"expected {EXPECTED_VERSES} verses, found {verse_total}")
    missing_omitted = sorted(OMITTED_VERSES - found_omitted)
    if missing_omitted:
        fail(errors, f"missing omitted-verse markers: {missing_omitted}")

    for extra in (ROOT / "README.md", ROOT / "PROVENANCE.md"):
        if extra.exists():
            text = extra.read_text(encoding="utf-8")
            check_links(extra, text, errors)

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    if "bible/bsb/" not in readme:
        fail(errors, "README.md does not name bible/bsb/")
    provenance = (ROOT / "PROVENANCE.md").read_text(encoding="utf-8")
    for needle in (
        "Wave 4",
        "Berean Standard Bible",
        "https://bereanbible.com/bsb.txt",
        "April 30, 2023",
        "public domain",
    ):
        if needle not in provenance:
            fail(errors, f"PROVENANCE.md missing {needle}")

    if errors:
        print("BSB verification FAILED:")
        for item in errors:
            print(f"  - {item}")
        return 1

    print("BSB verification passed.")
    print(f"  Books: {EXPECTED_BOOKS}")
    print(f"  Chapters: {EXPECTED_CHAPTERS}")
    print(f"  Verses: {EXPECTED_VERSES}")
    print("  UTF-8, no leftover HTML/XML tags, non-empty files, sequential verses, index links resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
