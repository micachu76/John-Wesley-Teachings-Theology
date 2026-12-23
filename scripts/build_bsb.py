#!/usr/bin/env python3
"""Build the public-domain Berean Standard Bible Markdown library.

Downloads the official BSB plain-text distribution from Berean Bible and writes
clean chapter files under bible/bsb/. Scripture text only: no footnotes,
commentary, or third-party apparatus.
"""

from __future__ import annotations

import hashlib
import re
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "scripts" / ".cache"
OUT = ROOT / "bible" / "bsb"
SOURCE_URL = "https://bereanbible.com/bsb.txt"
SOURCE_SHA256 = "2ac3af1de52d4e68261cba91d85c320b7eadc6560e830d99e591767b8ff5ca96"
UA = "JohnWesleyLibraryBSB/1.0 (public-domain Scripture archive)"

VERSE_RE = re.compile(r"^(.+?) (\d+):(\d+)\t(.*)$")

# source_name, folder, display_name, testament
BOOKS = [
    ("Genesis", "01-genesis", "Genesis", "OT"),
    ("Exodus", "02-exodus", "Exodus", "OT"),
    ("Leviticus", "03-leviticus", "Leviticus", "OT"),
    ("Numbers", "04-numbers", "Numbers", "OT"),
    ("Deuteronomy", "05-deuteronomy", "Deuteronomy", "OT"),
    ("Joshua", "06-joshua", "Joshua", "OT"),
    ("Judges", "07-judges", "Judges", "OT"),
    ("Ruth", "08-ruth", "Ruth", "OT"),
    ("1 Samuel", "09-1-samuel", "1 Samuel", "OT"),
    ("2 Samuel", "10-2-samuel", "2 Samuel", "OT"),
    ("1 Kings", "11-1-kings", "1 Kings", "OT"),
    ("2 Kings", "12-2-kings", "2 Kings", "OT"),
    ("1 Chronicles", "13-1-chronicles", "1 Chronicles", "OT"),
    ("2 Chronicles", "14-2-chronicles", "2 Chronicles", "OT"),
    ("Ezra", "15-ezra", "Ezra", "OT"),
    ("Nehemiah", "16-nehemiah", "Nehemiah", "OT"),
    ("Esther", "17-esther", "Esther", "OT"),
    ("Job", "18-job", "Job", "OT"),
    ("Psalm", "19-psalms", "Psalms", "OT"),
    ("Proverbs", "20-proverbs", "Proverbs", "OT"),
    ("Ecclesiastes", "21-ecclesiastes", "Ecclesiastes", "OT"),
    ("Song of Solomon", "22-song-of-solomon", "Song of Solomon", "OT"),
    ("Isaiah", "23-isaiah", "Isaiah", "OT"),
    ("Jeremiah", "24-jeremiah", "Jeremiah", "OT"),
    ("Lamentations", "25-lamentations", "Lamentations", "OT"),
    ("Ezekiel", "26-ezekiel", "Ezekiel", "OT"),
    ("Daniel", "27-daniel", "Daniel", "OT"),
    ("Hosea", "28-hosea", "Hosea", "OT"),
    ("Joel", "29-joel", "Joel", "OT"),
    ("Amos", "30-amos", "Amos", "OT"),
    ("Obadiah", "31-obadiah", "Obadiah", "OT"),
    ("Jonah", "32-jonah", "Jonah", "OT"),
    ("Micah", "33-micah", "Micah", "OT"),
    ("Nahum", "34-nahum", "Nahum", "OT"),
    ("Habakkuk", "35-habakkuk", "Habakkuk", "OT"),
    ("Zephaniah", "36-zephaniah", "Zephaniah", "OT"),
    ("Haggai", "37-haggai", "Haggai", "OT"),
    ("Zechariah", "38-zechariah", "Zechariah", "OT"),
    ("Malachi", "39-malachi", "Malachi", "OT"),
    ("Matthew", "40-matthew", "Matthew", "NT"),
    ("Mark", "41-mark", "Mark", "NT"),
    ("Luke", "42-luke", "Luke", "NT"),
    ("John", "43-john", "John", "NT"),
    ("Acts", "44-acts", "Acts", "NT"),
    ("Romans", "45-romans", "Romans", "NT"),
    ("1 Corinthians", "46-1-corinthians", "1 Corinthians", "NT"),
    ("2 Corinthians", "47-2-corinthians", "2 Corinthians", "NT"),
    ("Galatians", "48-galatians", "Galatians", "NT"),
    ("Ephesians", "49-ephesians", "Ephesians", "NT"),
    ("Philippians", "50-philippians", "Philippians", "NT"),
    ("Colossians", "51-colossians", "Colossians", "NT"),
    ("1 Thessalonians", "52-1-thessalonians", "1 Thessalonians", "NT"),
    ("2 Thessalonians", "53-2-thessalonians", "2 Thessalonians", "NT"),
    ("1 Timothy", "54-1-timothy", "1 Timothy", "NT"),
    ("2 Timothy", "55-2-timothy", "2 Timothy", "NT"),
    ("Titus", "56-titus", "Titus", "NT"),
    ("Philemon", "57-philemon", "Philemon", "NT"),
    ("Hebrews", "58-hebrews", "Hebrews", "NT"),
    ("James", "59-james", "James", "NT"),
    ("1 Peter", "60-1-peter", "1 Peter", "NT"),
    ("2 Peter", "61-2-peter", "2 Peter", "NT"),
    ("1 John", "62-1-john", "1 John", "NT"),
    ("2 John", "63-2-john", "2 John", "NT"),
    ("3 John", "64-3-john", "3 John", "NT"),
    ("Jude", "65-jude", "Jude", "NT"),
    ("Revelation", "66-revelation", "Revelation", "NT"),
]

OMITTED_NOTE = (
    "*[This verse is numbered in the official BSB text file and left empty, "
    "following the critical text.]*"
)

FRONT_MATTER = """\
---
Title: {title}
Book: {book}
Chapter: {chapter}
Translation: Berean Standard Bible (BSB)
Edition: "Berean Standard Bible, current official text updated to the 3rd printing"
Source URL: "{source}"
Public-Domain Basis: Dedicated to the public domain by Berean Bible on April 30, 2023. All uses freely permitted.
---
"""


def chapter_filename(chapter: int, chapter_count: int) -> str:
    width = 3 if chapter_count >= 100 else 2
    return f"{chapter:0{width}d}.md"


def download_source() -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    dest = CACHE / "bsb.txt"
    if dest.exists():
        digest = hashlib.sha256(dest.read_bytes()).hexdigest()
        if digest == SOURCE_SHA256:
            return dest
    req = urllib.request.Request(SOURCE_URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SOURCE_SHA256:
        raise SystemExit(
            f"Downloaded BSB SHA256 {digest} does not match documented {SOURCE_SHA256}"
        )
    dest.write_bytes(data)
    return dest


def parse_source(path: Path) -> dict[str, dict[int, list[tuple[int, str]]]]:
    text = path.read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    if len(lines) < 4:
        raise SystemExit("BSB source is too short")
    if "dedicated to the public domain" not in lines[1]:
        raise SystemExit("BSB source header is missing the public-domain dedication")

    books: dict[str, dict[int, list[tuple[int, str]]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for line_no, line in enumerate(lines[3:], start=4):
        match = VERSE_RE.match(line)
        if not match:
            raise SystemExit(f"Unparsed BSB line {line_no}: {line!r}")
        book, chapter, verse, body = match.groups()
        books[book][int(chapter)].append((int(verse), body))
    return books


def nav_links(folder: str, chapter: int, chapter_count: int) -> str:
    parts = [f"[{folder_display(folder)}](README.md)", "[BSB index](../INDEX.md)"]
    if chapter > 1:
        parts.append(f"[Previous chapter]({chapter_filename(chapter - 1, chapter_count)})")
    if chapter < chapter_count:
        parts.append(f"[Next chapter]({chapter_filename(chapter + 1, chapter_count)})")
    return " · ".join(parts)


def folder_display(folder: str) -> str:
    for _source, book_folder, display, _testament in BOOKS:
        if book_folder == folder:
            return display
    raise KeyError(folder)


def write_chapter(
    folder: str,
    display: str,
    chapter: int,
    chapter_count: int,
    verses: list[tuple[int, str]],
) -> None:
    path = OUT / folder / chapter_filename(chapter, chapter_count)
    title = f"{display} {chapter}"
    lines = [
        FRONT_MATTER.format(
            title=title,
            book=display,
            chapter=chapter,
            source=SOURCE_URL,
        ),
        f"# {title}",
        "",
        nav_links(folder, chapter, chapter_count),
        "",
    ]
    expected = 1
    for verse, body in verses:
        if verse != expected:
            raise SystemExit(f"{display} {chapter}: expected verse {expected}, found {verse}")
        text = body.strip()
        if text:
            lines.append(f"**{verse}** {text}")
        else:
            lines.append(f"**{verse}** {OMITTED_NOTE}")
        lines.append("")
        expected += 1
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def write_book_readme(
    folder: str,
    display: str,
    testament: str,
    chapters: dict[int, list[tuple[int, str]]],
) -> None:
    chapter_count = max(chapters)
    verse_count = sum(len(verses) for verses in chapters.values())
    lines = [
        f"# {display}",
        "",
        f"Berean Standard Bible, {display}.",
        f"{chapter_count} chapters, {verse_count} verses.",
        "",
        f"[BSB index](../INDEX.md)",
        "",
        "| Chapter | Verses |",
        "| --- | --- |",
    ]
    for chapter in range(1, chapter_count + 1):
        filename = chapter_filename(chapter, chapter_count)
        lines.append(
            f"| [{display} {chapter}]({filename}) | {len(chapters[chapter])} |"
        )
    testament_label = "Old Testament" if testament == "OT" else "New Testament"
    lines.extend(
        [
            "",
            f"{testament_label} book in the [Berean Standard Bible](../INDEX.md).",
            "",
        ]
    )
    (OUT / folder / "README.md").write_text("\n".join(lines), encoding="utf-8")


def write_index(stats: list[tuple[str, str, str, int, int]]) -> None:
    ot_books = sum(1 for item in stats if item[2] == "OT")
    nt_books = sum(1 for item in stats if item[2] == "NT")
    total_chapters = sum(item[3] for item in stats)
    total_verses = sum(item[4] for item in stats)
    lines = [
        "# Index: Berean Standard Bible (BSB)",
        "",
        "Complete public-domain Scripture text of the Berean Standard Bible.",
        "Official source: [bereanbible.com/bsb.txt](https://bereanbible.com/bsb.txt).",
        "Dedicated to the public domain by Berean Bible on April 30, 2023.",
        "",
        f"- Books: {len(stats)} ({ot_books} Old Testament, {nt_books} New Testament)",
        f"- Chapters: {total_chapters:,}",
        f"- Verses: {total_verses:,}",
        "",
        "Sixteen verse numbers are retained and left empty in the official BSB text,",
        "following the critical text: Matthew 17:21; 18:11; 23:14; Mark 7:16; 9:44;",
        "9:46; 11:26; 15:28; Luke 17:36; 23:17; John 5:4; Acts 8:37; 15:34; 24:7;",
        "28:29; Romans 16:24. Those verse numbers are preserved in the chapter files.",
        "",
        "See [PROVENANCE.md](../../PROVENANCE.md) for download URL, edition, and",
        "public-domain dedication.",
        "",
        "## Old Testament",
        "",
        "| # | Book | Chapters | Verses |",
        "| --- | --- | --- | --- |",
    ]
    for folder, display, testament, chapters, verses in stats:
        if testament != "OT":
            continue
        number = folder.split("-", 1)[0]
        lines.append(
            f"| {number} | [{display}]({folder}/README.md) · [{display} 1]({folder}/{chapter_filename(1, chapters)}) | {chapters} | {verses} |"
        )
    lines.extend(
        [
            "",
            "## New Testament",
            "",
            "| # | Book | Chapters | Verses |",
            "| --- | --- | --- | --- |",
        ]
    )
    for folder, display, testament, chapters, verses in stats:
        if testament != "NT":
            continue
        number = folder.split("-", 1)[0]
        lines.append(
            f"| {number} | [{display}]({folder}/README.md) · [{display} 1]({folder}/{chapter_filename(1, chapters)}) | {chapters} | {verses} |"
        )
    lines.extend(
        [
            "",
            "## How to read",
            "",
            "Open a book README for the chapter list, then read chapter files in order.",
            "Each chapter file contains the official BSB verse text with verse numbers.",
            "",
        ]
    )
    (OUT / "INDEX.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    source = download_source()
    parsed = parse_source(source)
    source_names = [book[0] for book in BOOKS]
    if list(parsed) != source_names:
        raise SystemExit(f"Unexpected book order: {list(parsed)}")

    if OUT.exists():
        for path in sorted(OUT.rglob("*"), reverse=True):
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                path.rmdir()
    OUT.mkdir(parents=True, exist_ok=True)

    stats: list[tuple[str, str, str, int, int]] = []
    total_chapters = 0
    total_verses = 0
    for source_name, folder, display, testament in BOOKS:
        chapters = parsed[source_name]
        chapter_count = max(chapters)
        if set(chapters) != set(range(1, chapter_count + 1)):
            raise SystemExit(f"{display} is missing chapters")
        book_dir = OUT / folder
        book_dir.mkdir(parents=True, exist_ok=True)
        verse_count = 0
        for chapter in range(1, chapter_count + 1):
            write_chapter(folder, display, chapter, chapter_count, chapters[chapter])
            verse_count += len(chapters[chapter])
        write_book_readme(folder, display, testament, chapters)
        stats.append((folder, display, testament, chapter_count, verse_count))
        total_chapters += chapter_count
        total_verses += verse_count

    write_index(stats)
    print(f"Wrote {len(BOOKS)} books, {total_chapters} chapters, {total_verses} verses")
    print(f"Source: {SOURCE_URL}")
    print(f"SHA256: {SOURCE_SHA256}")


if __name__ == "__main__":
    main()
