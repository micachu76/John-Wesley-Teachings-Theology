#!/usr/bin/env python3
"""Build Wave 2 of the public-domain John Wesley theological library.

Downloads verified pre-1931 / public-domain electronic sources and writes
clean Markdown under nt-notes/ and treatises/. Modern copyrighted apparatus
is stripped. This script does not touch README.md, sermons/, or index/.
"""

from __future__ import annotations

import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path("/tmp/wesley-src")
NT_DIR = ROOT / "nt-notes"
TR_DIR = ROOT / "treatises"

UA = "JohnWesleyLibraryWave2/1.0 (public-domain research archive)"

SOURCES = {
    "notes.xml": "https://www.ccel.org/ccel/wesley/notes.xml",
    "perfection.xml": "https://www.ccel.org/ccel/wesley/perfection.xml",
    "schaff3.xml": "https://www.ccel.org/ccel/schaff/creeds3.xml",
    "pg73833.txt": "https://www.gutenberg.org/cache/epub/73833/pg73833.txt",
    "pg77550.txt": "https://www.gutenberg.org/cache/epub/77550/pg77550.txt",
    "pg79413.txt": "https://www.gutenberg.org/cache/epub/79413/pg79413.txt",
    "pg68144.txt": " https://www.gutenberg.org/cache/epub/68144/pg68144.txt".strip(),
    "jackson10.pdf": "http://iglesiapueblonuevo.es/pdf/library/WW_10.PDF",
}

BOOKS = [
    ("01-matthew", "Matthew", 28, "The Sermon on the Mount, the kingdom of heaven, and Christ as teacher and Messiah."),
    ("02-mark", "Mark", 16, "The servant ministry of Jesus, mighty works, and the call to take up the cross."),
    ("03-luke", "Luke", 24, "The Saviour of the poor, prayer, and the wideness of God's mercy."),
    ("04-john", "John", 21, "The eternal Word, new birth, living water, and abiding in Christ."),
    ("05-acts", "Acts", 28, "The Holy Ghost, the infant Church, and the gospel going to the Gentiles."),
    ("06-romans", "Romans", 16, "Justification by faith, the witness of the Spirit, and holiness of heart."),
    ("07-1-corinthians", "1 Corinthians", 16, "The cross, spiritual gifts, love, and resurrection."),
    ("08-2-corinthians", "2 Corinthians", 13, "Comfort in affliction, the new covenant, and the grace of giving."),
    ("09-galatians", "Galatians", 6, "Liberty from the law as a covenant of works, and faith working by love."),
    ("10-ephesians", "Ephesians", 6, "Salvation by grace, the Church as Christ's body, and the whole armour of God."),
    ("11-philippians", "Philippians", 4, "The mind of Christ, joy in suffering, and contentment."),
    ("12-colossians", "Colossians", 4, "Christ the image of God, and putting off the old man."),
    ("13-1-thessalonians", "1 Thessalonians", 5, "Election, holiness, and the coming of the Lord."),
    ("14-2-thessalonians", "2 Thessalonians", 3, "Steadfastness under persecution and the man of sin."),
    ("15-1-timothy", "1 Timothy", 6, "Church order, godliness, and the good fight of faith."),
    ("16-2-timothy", "2 Timothy", 4, "Holding the form of sound words and finishing the course."),
    ("17-titus", "Titus", 3, "Sound doctrine, good works, and the washing of regeneration."),
    ("18-philemon", "Philemon", 1, "Christian brotherhood, restitution, and receiving the formerly enslaved as a brother."),
    ("19-hebrews", "Hebrews", 13, "Christ the great High Priest, better covenant, and faith."),
    ("20-james", "James", 5, "Faith evidenced by works, the tongue, and patience."),
    ("21-1-peter", "1 Peter", 5, "Living hope, holy conversation, and suffering as Christians."),
    ("22-2-peter", "2 Peter", 3, "Growth in grace, false teachers, and the day of the Lord."),
    ("23-1-john", "1 John", 5, "Fellowship with God, perfect love casting out fear, and the witness of the Spirit."),
    ("24-2-john", "2 John", 1, "Walking in truth and love, and refusing deceivers."),
    ("25-3-john", "3 John", 1, "Hospitality to the brethren and imitating good."),
    ("26-jude", "Jude", 1, "Contending for the faith once delivered to the saints."),
    ("27-revelation", "Revelation", 22, "The Lamb, the Church in conflict, and the new heaven and new earth."),
]

ROMAN = {
    "I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8,
    "IX": 9, "X": 10, "XI": 11, "XII": 12, "XIII": 13, "XIV": 14, "XV": 15,
    "XVI": 16, "XVII": 17, "XVIII": 18, "XIX": 19, "XX": 20, "XXI": 21,
    "XXII": 22, "XXIII": 23, "XXIV": 24, "XXV": 25, "XXVI": 26, "XXVII": 27,
    "XXVIII": 28,
}

TREATISES = [
    {
        "file": "a-plain-account-of-christian-perfection.md",
        "title": "A Plain Account of Christian Perfection",
        "year": "1766/1777",
        "summary": "Wesley's mature statement of Christian perfection as perfect love of God and neighbour, received by faith and always accompanied by humility.",
    },
    {
        "file": "the-character-of-a-methodist.md",
        "title": "The Character of a Methodist",
        "year": "1742",
        "summary": "A Methodist is defined not by opinions or customs but by the love of God shed abroad in the heart and a life of holiness.",
    },
    {
        "file": "general-rules-of-the-united-societies.md",
        "title": "The Nature, Design, and General Rules of the United Societies",
        "year": "1743",
        "summary": "The disciplinary charter of early Methodism: do no harm, do good, and attend upon the ordinances of God.",
    },
    {
        "file": "articles-of-religion-1784.md",
        "title": "Articles of Religion",
        "year": "1784",
        "summary": "Wesley's abridgment of the Thirty-nine Articles for American Methodism, stating Trinity, Scripture, justification, and the sacraments.",
    },
    {
        "file": "an-earnest-appeal-to-men-of-reason-and-religion.md",
        "title": "An Earnest Appeal to Men of Reason and Religion",
        "year": "1743",
        "summary": "A defence of Methodist doctrine and practice before reasonable and religious readers, centred on repentance, faith, and holiness.",
    },
    {
        "file": "the-principles-of-a-methodist.md",
        "title": "The Principles of a Methodist",
        "year": "1742",
        "summary": "Wesley answers charges concerning justification by faith, assurance, and Christian perfection.",
    },
    {
        "file": "advice-to-the-people-called-methodists.md",
        "title": "Advice to the People Called Methodists",
        "year": "1745",
        "summary": "Pastoral counsel to a newly named people: humility, unity, and perseverance in holiness of heart and life.",
    },
    {
        "file": "a-letter-to-a-roman-catholic.md",
        "title": "A Letter to a Roman Catholic",
        "year": "1749",
        "summary": "An irenic appeal for Protestant and Roman Catholic neighbours to love one another while holding their convictions.",
    },
    {
        "file": "thoughts-upon-slavery.md",
        "title": "Thoughts Upon Slavery",
        "year": "1774",
        "summary": "Wesley's public condemnation of the slave trade and domestic slavery as contrary to justice, mercy, and the gospel.",
    },
]


def local(tag: str) -> str:
    return tag.split("}")[-1]


def download(name: str, url: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    dest = CACHE / name
    if dest.exists() and dest.stat().st_size > 1000:
        return dest
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as resp:
        dest.write_bytes(resp.read())
    return dest


def parse_xml(path: Path) -> ET.Element:
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"<!DOCTYPE[^>]*>", "", text, count=1)
    return ET.fromstring(text)


def collapse_ws(text: str) -> str:
    text = html.unescape(text)
    text = text.replace("\xa0", " ").replace("\u2009", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", " ", text)
    return text.strip()


def inner_text(el: ET.Element) -> str:
    parts: list[str] = []

    def walk(node: ET.Element, in_italic: bool = False) -> None:
        tag = local(node.tag)
        if tag in {"style", "selector", "property"}:
            return
        italic = in_italic or tag in {"i", "em"}
        if node.text:
            chunk = node.text
            parts.append(f"*{chunk}*" if italic and chunk.strip() else chunk)
        for child in list(node):
            walk(child, italic)
            if child.tail:
                tail = child.tail
                parts.append(f"*{tail}*" if italic and tail.strip() else tail)

    walk(el)
    text = collapse_ws("".join(parts))
    text = re.sub(r"\*+", "*", text)
    text = text.replace("* *", " ")
    return text


def yaml_escape(value: str) -> str:
    if any(ch in value for ch in ":#{}[]&*!|>'\"%@`"):
        return '"' + value.replace('"', '\\"') + '"'
    return value


def write_md(path: Path, meta: dict[str, str], body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["---"]
    for key, value in meta.items():
        lines.append(f"{key}: {yaml_escape(value)}")
    lines.append("---")
    lines.append("")
    lines.append(body.strip() + "\n")
    path.write_text("\n".join(lines), encoding="utf-8")


def notes_block_to_md(container: ET.Element, skip_titles: set[str] | None = None) -> str:
    skip_titles = skip_titles or set()
    out: list[str] = []
    for el in list(container):
        tag = local(el.tag)
        if tag in {"scripCom"}:
            continue
        if tag in {"h1", "h2", "h3", "h4"}:
            title = collapse_ws("".join(el.itertext()))
            if title in skip_titles:
                continue
            level = {"h1": "#", "h2": "##", "h3": "###", "h4": "####"}[tag]
            out.append(f"{level} {title}")
            out.append("")
            continue
        if tag == "p":
            text = inner_text(el)
            if not text:
                continue
            cls = el.attrib.get("class", "")
            if cls.startswith("List"):
                indent = "  " * (int(cls[-1]) - 1) if cls[-1].isdigit() else ""
                out.append(f"{indent}- {text}")
            else:
                m = re.match(r"^(\d+(?:\s*,\s*\d+)*)\.\s+(.*)$", text)
                if m:
                    out.append(f"**{m.group(1)}.** {m.group(2)}")
                else:
                    out.append(text)
            out.append("")
            continue
        if tag in {"div", "div2", "div3"}:
            nested = notes_block_to_md(el, skip_titles)
            if nested:
                out.append(nested)
    return "\n".join(out).strip() + "\n"


def build_nt_notes() -> None:
    root = parse_xml(download("notes.xml", SOURCES["notes.xml"]))
    body = next(el for el in root if local(el.tag) == "ThML.body")
    nt = next(el for el in body if local(el.tag) == "div1" and el.attrib.get("id") == "i")
    div2s = [el for el in nt if local(el.tag) == "div2"]
    preface = div2s[0]
    source_url = "https://www.ccel.org/ccel/wesley/notes.xml"
    edition = "Explanatory Notes Upon the New Testament (1755); CCEL public-domain ThML of Wesley's Notes on the Bible"

    preface_md = notes_block_to_md(preface, skip_titles={"PREFACE"})
    write_md(
        NT_DIR / "00-preface.md",
        {
            "Title": "Preface to Explanatory Notes Upon the New Testament",
            "Author": "John Wesley",
            "Book": "Preface",
            "Chapter": "Preface",
            "Year": "1755",
            "Edition": edition,
            "Source URL": source_url,
            "Public-Domain Basis": "Wesley died in 1791; the 1755 work and CCEL electronic edition are marked Public Domain. Original publication and source edition are prior to 1931.",
        },
        "# Preface to Explanatory Notes Upon the New Testament\n\n" + preface_md,
    )

    book_divs = div2s[1:]
    if len(book_divs) != 27:
        raise SystemExit(f"Expected 27 NT books, found {len(book_divs)}")

    index_lines = [
        "# Index: Explanatory Notes Upon the New Testament",
        "",
        "John Wesley, *Explanatory Notes Upon the New Testament* (1755).",
        "Unabridged public-domain notes from the CCEL ThML edition.",
        "",
        f"- [Preface](00-preface.md)",
        "",
        "| # | Book | Chapters | Wesleyan highlights |",
        "| --- | --- | --- | --- |",
    ]

    total_chapters = 0
    for (folder, book, expected, highlight), div2 in zip(BOOKS, book_divs):
        d3s = [el for el in div2 if local(el.tag) == "div3"]
        intro = None
        chapters: list[tuple[int, ET.Element]] = []
        for d3 in d3s:
            title = d3.attrib.get("title", "")
            if title.lower().startswith("introduction"):
                intro = d3
                continue
            kids = [local(c.tag) for c in d3]
            if kids == ["h3"]:
                continue
            if title not in ROMAN:
                raise SystemExit(f"Unrecognized chapter title {title!r} in {book}")
            chapters.append((ROMAN[title], d3))
        if len(chapters) != expected:
            raise SystemExit(f"{book}: expected {expected} chapters, found {len(chapters)}")
        total_chapters += len(chapters)

        book_dir = NT_DIR / folder
        if intro is not None:
            intro_md = notes_block_to_md(intro)
            write_md(
                book_dir / "00-introduction.md",
                {
                    "Title": f"Introduction to {book}",
                    "Author": "John Wesley",
                    "Book": book,
                    "Chapter": "Introduction",
                    "Year": "1755",
                    "Edition": edition,
                    "Source URL": source_url,
                    "Public-Domain Basis": "Wesley died in 1791; CCEL marks this electronic edition Public Domain.",
                },
                f"# Introduction to {book}\n\n" + intro_md,
            )

        for num, d3 in chapters:
            chapter_md = notes_block_to_md(d3, skip_titles={d3.attrib.get("title", "")})
            nav = []
            if num > 1:
                nav.append(f"[Previous chapter]({num-1:02d}.md)")
            nav.append(f"[{book} introduction](00-introduction.md)" if intro is not None else "[Notes index](../INDEX.md)")
            if num < expected:
                nav.append(f"[Next chapter]({num+1:02d}.md)")
            body = (
                f"# {book} {num}\n\n"
                + " · ".join(nav)
                + "\n\n"
                + chapter_md
            )
            write_md(
                book_dir / f"{num:02d}.md",
                {
                    "Title": f"Notes on {book} {num}",
                    "Author": "John Wesley",
                    "Book": book,
                    "Chapter": str(num),
                    "Year": "1755",
                    "Edition": edition,
                    "Source URL": source_url,
                    "Public-Domain Basis": "Wesley died in 1791; CCEL marks this electronic edition Public Domain.",
                },
                body,
            )

        first = f"{folder}/01.md"
        intro_link = f"{folder}/00-introduction.md"
        index_lines.append(
            f"| {folder[:2]} | [{book}]({first}) · [Introduction]({intro_link}) | {expected} | {highlight} |"
        )

    if total_chapters != 260:
        raise SystemExit(f"Expected 260 chapters, found {total_chapters}")

    index_lines.extend(
        [
            "",
            "## How to use these notes",
            "",
            "Open a book introduction for Wesley's outline, then read chapter files in order.",
            "Each chapter file contains Wesley's unabridged notes for that chapter.",
            "See [LIBRARY_GUIDE.md](../LIBRARY_GUIDE.md) and [PROVENANCE.md](../PROVENANCE.md).",
            "",
        ]
    )
    (NT_DIR / "INDEX.md").write_text("\n".join(index_lines), encoding="utf-8")


def gutenberg_body(text: str) -> str:
    start = re.search(r"\*\*\* START OF THE PROJECT GUTENBERG EBOOK .*?\*\*\*", text)
    end = re.search(r"\*\*\* END OF THE PROJECT GUTENBERG EBOOK .*?\*\*\*", text)
    if not start or not end:
        raise SystemExit("Gutenberg markers not found")
    return text[start.end() : end.start()]


def strip_gutenberg_notes(text: str) -> str:
    text = text.replace("\r\n", "\n")
    text = re.sub(r"[♦♠♥♣]", "", text)
    lines = []
    skip_note = False
    for line in text.split("\n"):
        stripped = line.strip()
        if re.search(r"per Errata", stripped, re.I):
            skip_note = True
            continue
        if skip_note:
            if not stripped:
                skip_note = False
            continue
        if stripped.startswith("Illustration:"):
            continue
        if stripped in {"[Illustration]", "[Price TWO-PENCE.]"}:
            continue
        lines.append(line.rstrip())
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def clean_gutenberg(text: str) -> str:
    text = strip_gutenberg_notes(text)

    def _italic(match: re.Match[str]) -> str:
        inner = re.sub(r"\s+", " ", match.group(1)).strip()
        return f"*{inner}*"

    text = re.sub(r"_([^_]+)_", _italic, text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def extract_between(text: str, start_pat: str, end_pat: str | None) -> str:
    start = re.search(start_pat, text, re.S)
    if not start:
        raise SystemExit(f"Start pattern not found: {start_pat}")
    rest = text[start.start() :]
    if end_pat:
        end = re.search(end_pat, rest[1:], re.S)
        if not end:
            raise SystemExit(f"End pattern not found: {end_pat}")
        rest = rest[: end.start() + 1]
    return rest.strip() + "\n"


def thml_div_to_md(container: ET.Element) -> str:
    out: list[str] = []

    def emit_paragraph(el: ET.Element) -> None:
        text = inner_text(el)
        if not text:
            return
        if "Edited by George Lyons" in text:
            return
        cls = el.attrib.get("class", "")
        if cls == "right":
            out.append(f"*{text}*")
        else:
            out.append(text)
        out.append("")

    def walk(el: ET.Element) -> None:
        tag = local(el.tag)
        if tag in {"h1", "h2", "h3", "h4"}:
            title = collapse_ws("".join(el.itertext()))
            level = {"h1": "#", "h2": "##", "h3": "###", "h4": "####"}[tag]
            out.append(f"{level} {title}")
            out.append("")
            return
        if tag == "p":
            emit_paragraph(el)
            return
        if tag == "l":
            text = inner_text(el)
            if text:
                out.append(text + "  ")
            return
        if tag == "verse":
            for child in list(el):
                walk(child)
            out.append("")
            return
        if tag == "hr":
            return
        if tag in {"div", "div1", "div2", "div3"}:
            for child in list(el):
                walk(child)

    walk(container)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"


def clean_ocr_letter(raw: str) -> str:
    raw = raw.replace("\x0c", "\n")
    lines = []
    for line in raw.splitlines():
        s = line.strip()
        if not s:
            lines.append("")
            continue
        if re.fullmatch(r"LETTER TO A\s+ROMAN\s+CATHOLIC\.?", s, re.I):
            continue
        if s in {"———", "—————"}:
            continue
        if re.fullmatch(r"\d{2,3}", s):
            continue
        lines.append(s)
    text = "\n".join(lines)
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    joined = re.sub(r"\s+", " ", text).strip()
    joined = joined.replace("YoU have", "YOU have")
    joined = joined.replace("methermost hell", "nethermost hell")
    joined = joined.replace("unkind affliction", "unkind affection")
    joined = joined.replace("conscience voice of offense", "conscience void of offence")
    joined = joined.replace("observances your please", "observances you please")
    joined = joined.replace("expression wbich", "expression which")
    joined = joined.replace("Judea,under", "Judea, under")
    joined = joined.replace("whatso ever", "whatsoever")
    joined = joined.replace("Olet you and I", "O let you and I")
    joined = joined.replace("Pastors, an submits", "Pastors, and submits")
    parts = re.split(r"(?=\b(?:[1-9]|1[0-7])\.\s)", joined)
    paragraphs = [p.strip() for p in parts if p.strip()]
    # Keep the closing salutation as its own paragraph.
    rebuilt: list[str] = []
    for para in paragraphs:
        para = para.replace(" I am Your affectionate servant", "\n\nI am\n\nYour affectionate servant")
        para = para.replace(" DUBLIN, July 18, 1749", "\n\nDUBLIN, July 18, 1749")
        rebuilt.append(para)
    return "\n\n".join(rebuilt).strip() + "\n"


def extract_letter() -> str:
    pdf = download("jackson10.pdf", SOURCES["jackson10.pdf"])
    txt_path = CACHE / "jackson10.txt"
    import subprocess

    subprocess.check_call(["pdftotext", str(pdf), str(txt_path)])
    text = txt_path.read_text(encoding="utf-8", errors="replace")
    start = text.find("LETTER TO A ROMAN CATHOLIC")
    end = text.find("DUBLIN, July 18, 1749")
    if start < 0 or end < 0:
        raise SystemExit("Could not locate Letter to a Roman Catholic in Jackson vol. 10")
    chunk = text[start:end + len("DUBLIN, July 18, 1749")]
    return clean_ocr_letter(chunk)


def extract_articles() -> str:
    root = parse_xml(download("schaff3.xml", SOURCES["schaff3.xml"]))
    target = None
    for el in root.iter():
        if local(el.tag) == "div2" and el.attrib.get("id") == "v.vi":
            target = el
            break
    if target is None:
        raise SystemExit("Schaff Methodist Articles section not found")
    out = [
        "# Methodist Articles of Religion",
        "",
        "Wesley's 1784 abridgment for the American Methodists.",
        "The clean public-domain text below is taken from Philip Schaff, *Creeds of Christendom*, Volume III (1877), which prints the Articles from the 1872 *Doctrines and Discipline of the Methodist Episcopal Church*.",
        "Article XXIII, as printed in that later Discipline, was adopted in 1804. Wesley's 1784 text contained twenty-four articles.",
        "",
    ]
    skip_intro = True
    for el in list(target):
        tag = local(el.tag)
        if tag in {"h3", "pb", "div"}:
            continue
        if tag != "p":
            continue
        text = inner_text(el)
        if not text:
            continue
        if skip_intro:
            if text.startswith("[The Twenty-five") or text.startswith("The text is taken"):
                continue
            skip_intro = False
        if re.match(r"^[IVX]+\.\s", text) or text.startswith("XX"):
            out.append(f"## {text}")
        else:
            out.append(text)
        out.append("")
    return "\n".join(out).strip() + "\n"


def build_treatises() -> None:
    TR_DIR.mkdir(parents=True, exist_ok=True)

    # Plain Account — CCEL / Jackson 1872
    root = parse_xml(download("perfection.xml", SOURCES["perfection.xml"]))
    body = next(el for el in root if local(el.tag) == "ThML.body")
    main = next(el for el in body if local(el.tag) == "div1" and el.attrib.get("id") == "ii")
    perfection_md = thml_div_to_md(main)
    write_md(
        TR_DIR / "a-plain-account-of-christian-perfection.md",
        {
            "Title": "A Plain Account of Christian Perfection",
            "Author": "John Wesley",
            "Year": "1766/1777",
            "Edition": "Thomas Jackson, The Works of John Wesley (1872), vol. 11; CCEL ThML",
            "Source URL": "https://www.ccel.org/ccel/wesley/perfection.xml",
            "Public-Domain Basis": "Wesley died in 1791; Jackson edition published 1872; both prior to 1931. Modern CCEL staff description and a later Wesley Center editorial credit were omitted.",
        },
        perfection_md,
    )

    vol14 = strip_gutenberg_notes(gutenberg_body(download("pg73833.txt", SOURCES["pg73833.txt"]).read_text(encoding="utf-8")))
    appeal = clean_gutenberg(extract_between(
        vol14,
        r"An EARNEST APPEAL\s+TO MEN OF\s+REASON and RELIGION\.",
        r"A farther APPEAL\s+To MEN of\s+REASON and RELIGION\.",
    ))
    write_md(
        TR_DIR / "an-earnest-appeal-to-men-of-reason-and-religion.md",
        {
            "Title": "An Earnest Appeal to Men of Reason and Religion",
            "Author": "John Wesley",
            "Year": "1743",
            "Edition": "The Works of the Rev. John Wesley, Bristol: William Pine, 1772, vol. 14; Project Gutenberg eBook #73833",
            "Source URL": "https://www.gutenberg.org/ebooks/73833",
            "Public-Domain Basis": "Project Gutenberg marks this eBook public domain in the USA. The Pine edition is an 18th-century printing.",
        },
        "# An Earnest Appeal to Men of Reason and Religion\n\n" + appeal,
    )

    vol15 = strip_gutenberg_notes(gutenberg_body(download("pg77550.txt", SOURCES["pg77550.txt"]).read_text(encoding="utf-8")))
    rules = clean_gutenberg(extract_between(
        vol15,
        r"THE _Nature_, _Design_, and _General Rules_,\s+OF THE UNITED SOCIETIES,",
        r"MINUTES\s+OF SOME LATE\s+CONVERSATIONS,",
    ))
    write_md(
        TR_DIR / "general-rules-of-the-united-societies.md",
        {
            "Title": "The Nature, Design, and General Rules of the United Societies",
            "Author": "John Wesley",
            "Year": "1743",
            "Edition": "The Works of the Rev. John Wesley, Bristol: William Pine, 1771, vol. 15; Project Gutenberg eBook #77550",
            "Source URL": "https://www.gutenberg.org/ebooks/77550",
            "Public-Domain Basis": "Project Gutenberg marks this eBook public domain in the USA. The Pine edition is an 18th-century printing.",
        },
        "# The Nature, Design, and General Rules of the United Societies\n\n" + rules,
    )
    character = clean_gutenberg(extract_between(
        vol15,
        r"The CHARACTER of a METHODIST\.",
        r"A short HISTORY of METHODISM\.",
    ))
    write_md(
        TR_DIR / "the-character-of-a-methodist.md",
        {
            "Title": "The Character of a Methodist",
            "Author": "John Wesley",
            "Year": "1742",
            "Edition": "The Works of the Rev. John Wesley, Bristol: William Pine, 1771, vol. 15; Project Gutenberg eBook #77550",
            "Source URL": "https://www.gutenberg.org/ebooks/77550",
            "Public-Domain Basis": "Project Gutenberg marks this eBook public domain in the USA. The Pine edition is an 18th-century printing.",
        },
        "# The Character of a Methodist\n\n" + character,
    )

    vol16 = strip_gutenberg_notes(gutenberg_body(download("pg79413.txt", SOURCES["pg79413.txt"]).read_text(encoding="utf-8")))
    advice = clean_gutenberg(extract_between(
        vol16,
        r"ADVICE\s+To the PEOPLE called\s+METHODISTS\.",
        r"The PRINCIPLES of a\s+METHODIST\.\s+Written in 1740\.",
    ))
    write_md(
        TR_DIR / "advice-to-the-people-called-methodists.md",
        {
            "Title": "Advice to the People Called Methodists",
            "Author": "John Wesley",
            "Year": "1745",
            "Edition": "The Works of the Rev. John Wesley, Bristol: William Pine, 1771, vol. 16; Project Gutenberg eBook #79413",
            "Source URL": "https://www.gutenberg.org/ebooks/79413",
            "Public-Domain Basis": "Project Gutenberg marks this eBook public domain in the USA. The Pine edition is an 18th-century printing.",
        },
        "# Advice to the People Called Methodists\n\n" + advice,
    )
    principles = clean_gutenberg(extract_between(
        vol16,
        r"The PRINCIPLES of a\s+METHODIST\.\s+Written in 1740\.",
        r"AN\s+ANSWER\s+TO THE\s+Rev\. Mr\. _Church_’s REMARKS",
    ))
    write_md(
        TR_DIR / "the-principles-of-a-methodist.md",
        {
            "Title": "The Principles of a Methodist",
            "Author": "John Wesley",
            "Year": "1742",
            "Edition": "The Works of the Rev. John Wesley, Bristol: William Pine, 1771, vol. 16; Project Gutenberg eBook #79413",
            "Source URL": "https://www.gutenberg.org/ebooks/79413",
            "Public-Domain Basis": "Project Gutenberg marks this eBook public domain in the USA. The Pine edition is an 18th-century printing. The later 'Farther Explained' sequel is a separate work and is not included here.",
        },
        "# The Principles of a Methodist\n\n" + principles,
    )

    slavery_raw = gutenberg_body(download("pg68144.txt", SOURCES["pg68144.txt"]).read_text(encoding="utf-8"))
    slavery_raw = slavery_raw.split("Transcriber’s Note")[0]
    slavery_raw = slavery_raw.split("FINIS")[0]
    slavery = clean_gutenberg(slavery_raw)
    write_md(
        TR_DIR / "thoughts-upon-slavery.md",
        {
            "Title": "Thoughts Upon Slavery",
            "Author": "John Wesley",
            "Year": "1774",
            "Edition": "Fifth edition, London: G. Paramore, 1792; Project Gutenberg eBook #68144",
            "Source URL": "https://www.gutenberg.org/ebooks/68144",
            "Public-Domain Basis": "Project Gutenberg marks this eBook public domain in the USA. The 1792 printing is prior to 1931.",
        },
        "# Thoughts Upon Slavery\n\n" + slavery,
    )

    write_md(
        TR_DIR / "articles-of-religion-1784.md",
        {
            "Title": "Articles of Religion",
            "Author": "John Wesley",
            "Year": "1784",
            "Edition": "Philip Schaff, Creeds of Christendom, Volume III (1877), from the 1872 Methodist Episcopal Discipline",
            "Source URL": "https://www.ccel.org/ccel/schaff/creeds3.xml",
            "Public-Domain Basis": "Schaff published in 1877 and died in 1893; CCEL marks the electronic edition Public Domain. The 1872 Discipline text is prior to 1931. Schaff's modern-looking introductory comment was omitted; the Articles themselves are printed in full.",
        },
        extract_articles(),
    )

    letter = extract_letter()
    write_md(
        TR_DIR / "a-letter-to-a-roman-catholic.md",
        {
            "Title": "A Letter to a Roman Catholic",
            "Author": "John Wesley",
            "Year": "1749",
            "Edition": "Thomas Jackson, The Works of the Rev. John Wesley (1872), vol. 10; photo-offset reprint digitized from the public-domain Jackson text",
            "Source URL": "http://iglesiapueblonuevo.es/pdf/library/WW_10.PDF",
            "Public-Domain Basis": "Original letter 1749; Jackson edition 1872. Both prior to 1931. The digitized Jackson text was cleaned of page numbers; no modern scholarly notes were present in the extracted letter.",
        },
        "# A Letter to a Roman Catholic\n\n" + letter,
    )

    index = [
        "# Index: Core Theological Treatises and Doctrinal Standards",
        "",
        "Full unabridged public-domain texts of foundational Wesley works.",
        "",
        "| Title | Year | Summary |",
        "| --- | --- | --- |",
    ]
    for item in TREATISES:
        index.append(
            f"| [{item['title']}]({item['file']}) | {item['year']} | {item['summary']} |"
        )
    index.extend(
        [
            "",
            "See [LIBRARY_GUIDE.md](../LIBRARY_GUIDE.md) and [PROVENANCE.md](../PROVENANCE.md).",
            "",
        ]
    )
    (TR_DIR / "INDEX.md").write_text("\n".join(index), encoding="utf-8")


def main() -> int:
    for name, url in SOURCES.items():
        print(f"Fetching {name} ...")
        download(name, url)
    print("Building nt-notes/ ...")
    build_nt_notes()
    print("Building treatises/ ...")
    build_treatises()
    print("Wave 2 build complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
