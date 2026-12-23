#!/usr/bin/env python3
"""Build Wave 3 of the public-domain John Wesley theological library.

Downloads verified pre-1931 / public-domain electronic sources and writes
clean Markdown under hymns/, journal/, letters/, and heritage/.
"""

from __future__ import annotations

import html
import re
import subprocess
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path("/tmp/wesley-src/wave3")
UA = "JohnWesleyLibraryWave3/1.0 (public-domain research archive)"

HYMN_TOC = "https://www.ccel.org/w/wesley/hymn/jw.html"
HYMN_BASE = "https://www.ccel.org/w/wesley/hymn/"
JACKSON = "http://iglesiapueblonuevo.es/pdf/library/WW_{:02d}.PDF"
WATSON_TXT = "https://sermonindex.net/ebooks/t/theological-institutes-by-richard-watson.txt"
FLETCHER_PAGES = [
    ("01-first-check.md", "First Check to Antinomianism", "1771",
     "https://www.gospeltruth.net/fletcher/5cks-check1.htm",
     "Fletcher vindicates Wesley's 1770 Minutes and the evangelical balance of faith and works."),
    ("02-second-check.md", "Second Check to Antinomianism", "1771",
     "https://www.gospeltruth.net/fletcher/5cks-check2.htm",
     "A reply to Mr. Shirley's Narrative, defending a second justification by works."),
    ("03-third-check.md", "Third Check to Antinomianism", "1772",
     "https://www.gospeltruth.net/fletcher/5cks-check3.htm",
     "Remarks on Richard Hill's letters concerning faithfulness, merit, and finished salvation."),
    ("04-fourth-check.md", "Fourth Check to Antinomianism", "1772",
     "https://www.gospeltruth.net/fletcher/5cks-check4.htm",
     "St. James's pure religion defended against Richard and Rowland Hill."),
    ("05-fifth-check-part-1.md", "Fifth Check to Antinomianism, Part First", "1775",
     "https://www.gospeltruth.net/fletcher/5cks-check5pt1.htm",
     "Answer to Richard Hill's Finishing Stroke, with remarks on Mr. Fulsome's Antinomian creed."),
    ("06-fifth-check-part-2.md", "Fifth Check to Antinomianism, Part Second", "1775",
     "https://www.gospeltruth.net/fletcher/5cks-check5pt2.htm",
     "Defence of sincere obedience, the law of liberty, and conditional perseverance against Mr. Berridge."),
]
POPE_PDFS = [
    (1, "https://www.swartzentrover.com/cotor/E-Books/holiness/Compendium/A%20Compendium%20of%20Christian%20Theology%20-%20Volume%201.pdf"),
    (2, "https://www.swartzentrover.com/cotor/E-Books/holiness/Compendium/A%20Compendium%20of%20Christian%20Theology%20-%20Volume%202.pdf"),
    (3, "https://www.swartzentrover.com/cotor/E-Books/holiness/Compendium/A%20Compendium%20of%20Christian%20Theology%20-%20Volume%203.pdf"),
]

HYMN_SECTIONS = [
    ("01-part-i-introductory", "01-exhorting-sinners-to-return-to-god.md", "Part I, Section I", "Exhorting Sinners to return to God", 1, 11),
    ("01-part-i-introductory", "02-the-pleasantness-of-religion.md", "Part I, Section II.1", "Describing the Pleasantness of Religion", 12, 21),
    ("01-part-i-introductory", "03-the-goodness-of-god.md", "Part I, Section II.2", "Describing the Goodness of God", 22, 40),
    ("01-part-i-introductory", "04-death.md", "Part I, Section II.3", "Describing Death", 41, 53),
    ("01-part-i-introductory", "05-judgment.md", "Part I, Section II.4", "Describing Judgment", 54, 66),
    ("01-part-i-introductory", "06-heaven.md", "Part I, Section II.5", "Describing Heaven", 67, 79),
    ("01-part-i-introductory", "07-hell.md", "Part I, Section II.6", "Describing Hell", 80, 80),
    ("01-part-i-introductory", "08-praying-for-a-blessing.md", "Part I, Section III", "Praying for a Blessing", 81, 90),
    ("02-part-ii-convincing", "01-describing-formal-religion.md", "Part II, Section I", "Describing Formal Religion", 91, 94),
    ("02-part-ii-convincing", "02-describing-inward-religion.md", "Part II, Section II", "Describing Inward Religion", 95, 98),
    ("03-part-iii-repentance", "01-praying-for-repentance.md", "Part III, Section I", "Praying for Repentance", 99, 107),
    ("03-part-iii-repentance", "02-mourners-convinced-of-sin.md", "Part III, Section II", "For Mourners convinced of Sin", 108, 167),
    ("03-part-iii-repentance", "03-convinced-of-backsliding.md", "Part III, Section III", "For Persons convinced of Backsliding", 168, 181),
    ("03-part-iii-repentance", "04-backsliders-recovered.md", "Part III, Section IV", "For Backsliders recovered", 182, 188),
    ("04-part-iv-believers", "01-believers-rejoicing.md", "Part IV, Section I", "For Believers Rejoicing", 189, 264),
    ("04-part-iv-believers", "02-fighting.md", "Part IV, Section II", "For Believers Fighting", 265, 290),
    ("04-part-iv-believers", "03-praying.md", "Part IV, Section III", "For Believers Praying", 291, 304),
    ("04-part-iv-believers", "04-watching.md", "Part IV, Section IV", "For Believers Watching", 305, 320),
    ("04-part-iv-believers", "05-working.md", "Part IV, Section V", "For Believers Working", 321, 328),
    ("04-part-iv-believers", "06-suffering.md", "Part IV, Section VI", "For Believers Suffering", 329, 339),
    ("04-part-iv-believers", "07-seeking-for-full-redemption.md", "Part IV, Section VII", "Seeking for Full Redemption", 340, 417),
    ("04-part-iv-believers", "08-saved.md", "Part IV, Section VIII", "For Believers Saved", 418, 440),
    ("04-part-iv-believers", "09-interceding-for-the-world.md", "Part IV, Section IX", "Interceding for the World", 441, 477),
    ("05-part-v-society", "01-for-the-society-meeting.md", "Part V, Section I", "For the Society Meeting", 478, 487),
    ("05-part-v-society", "02-giving-thanks.md", "Part V, Section II", "Giving Thanks", 488, 500),
    ("05-part-v-society", "03-praying.md", "Part V, Section III", "Praying", 501, 525),
]

JOURNAL_SECTIONS = [
    (1, "NUMBER I", "01-number-i-1735-1738-georgia.md", "Number I: October 14, 1735, to February 1, 1738", "Georgia mission, from embarking to the return to London."),
    (1, "NUMBER II", "02-number-ii-1738-aldersgate.md", "Number II: February 1, 1738, to August 12, 1738", "Return from Georgia, Peter Böhler, and Aldersgate Street."),
    (1, "NUMBER III", "03-number-iii-1738-1739.md", "Number III: August 12, 1738, to November 1, 1739", "Herrnhut visit and the beginning of the English revival."),
    (1, "NUMBER IV", "04-number-iv-1739-1741.md", "Number IV: November 1, 1739, to September 3, 1741", "Field preaching, societies, and the first controversies."),
    (1, "NUMBER V", "05-number-v-1741-1743.md", "Number V: September 3, 1741, to October 27, 1743", "Widening itinerancy and the ordering of the societies."),
    (1, "NUMBER VI", "06-number-vi-1743-1746.md", "Number VI: October 27, 1743, to November 17, 1746", "Conferences, persecution, and the spread of the work."),
    (2, "NUMBER VII", "07-number-vii-1746-1749.md", "Number VII", "Continued itinerancy in England, Wales, and Ireland."),
    (2, "NUMBER VIII", "08-number-viii.md", "Number VIII", "Journal extract continuing the revival narrative."),
    (2, "NUMBER IX", "09-number-ix.md", "Number IX", "Journal extract continuing the revival narrative."),
    (2, "NUMBER X", "10-number-x.md", "Number X", "Journal extract continuing the revival narrative."),
    (2, "NUMBER XI", "11-number-xi.md", "Number XI", "Journal extract continuing the revival narrative."),
    (3, "NUMBER XII", "12-number-xii-1760-1762.md", "Number XII: December 31, 1760, to October 28, 1762", "The 1760s, including the perfection revival and its excesses."),
    (3, "NUMBER XIII", "13-number-xiii-1762-1765.md", "Number XIII: October 29, 1762, to May 25, 1765", "Pastoral oversight of the connexion."),
    (3, "NUMBER XIV", "14-number-xiv-1765-1768.md", "Number XIV: May 27, 1765, to May 5, 1768", "Continued circuits and doctrinal controversies."),
    (3, "NUMBER XV", "15-number-xv-1768-1770.md", "Number XV: May 14, 1768, to September 1, 1770", "The years leading to the 1770 Minutes."),
    (3, "NUMBER XVI", "16-number-xvi-1770-1773.md", "Number XVI: September 2, 1770, to September 12, 1773", "After the Minutes controversy."),
    (4, "NUMBER XVII", "17-number-xvii-1773-1776.md", "Number XVII: September 13, 1773, to January 2, 1776", "Late itinerancy and the American crisis."),
    (4, "NUMBER XVIII", "18-number-xviii-1776-1779.md", "Number XVIII: January 1, 1776, to August 8, 1779", "Journals of the later 1770s."),
    (4, "NUMBER XIX", "19-number-xix-1779-1782.md", "Number XIX: August 9, 1779, to September 3, 1782", "Journals of the early 1780s."),
    (4, "NUMBER XX", "20-number-xx-1782-1786.md", "Number XX: September 4, 1782, to June 28, 1786", "Including the 1784 settlement of American Methodism."),
    (4, "NUMBER XXI", "21-number-xxi-1786-1790.md", "Number XXI: June 29, 1786, to October 24, 1790", "The last published journal extract."),
]

ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
HTML_TAG = re.compile(r"</?[A-Za-z][^>]*>")
LETTER_HEAD = re.compile(
    r"(?m)^\s*([IVXLCDM]+)\.?\s*(?:[—–\-‒―\uf8e7]+)?\s*(To .+?)\s*$"
)
VALID_ROMAN = re.compile(
    r"^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$"
)


def roman_to_int(value: str) -> int:
    total = 0
    prev = 0
    for char in reversed(value):
        current = ROMAN_VALUES[char]
        if current < prev:
            total -= current
        else:
            total += current
            prev = current
    return total


def download(name: str, url: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    dest = CACHE / name
    if dest.exists() and dest.stat().st_size > 200:
        return dest
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as resp:
        dest.write_bytes(resp.read())
    return dest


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


def strip_tags_check(text: str) -> str:
    text = HTML_TAG.sub("", text)
    return text


def clean_pdf_text(text: str) -> str:
    text = text.replace("\u00a0", " ").replace("\uf8e7", "—").replace("\u00ad", "")
    text = text.replace("\f", "\n")
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if re.fullmatch(r"\d{1,4}", stripped):
            continue
        if stripped in {"THE WORKS OF JOHN WESLEY", "HYPERTEXT TABLE OF CONTENTS", "HYPERTEXT T ABLE OF CONTENTS"}:
            continue
        lines.append(line.rstrip())
    text = "\n".join(lines)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def pdf_to_text(pdf: Path) -> str:
    txt = pdf.with_suffix(".txt")
    if not txt.exists() or txt.stat().st_size < 1000:
        subprocess.check_call(["pdftotext", "-layout", str(pdf), str(txt)])
    return txt.read_text(encoding="utf-8", errors="replace")


class HymnHTML(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self._skip = False
        self._in_body = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "body":
            self._in_body = True
        if tag in {"script", "style"}:
            self._skip = True
        if not self._in_body or self._skip:
            return
        if tag in {"p", "h1", "h2", "h3", "h4", "br", "div"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"}:
            self._skip = False
        if tag == "body":
            self._in_body = False
        if tag in {"p", "h1", "h2", "h3", "h4", "div"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._in_body and not self._skip:
            self.parts.append(data)

    def text(self) -> str:
        raw = html.unescape("".join(self.parts))
        raw = raw.replace("\xa0", " ")
        lines = [re.sub(r"[ \t]+", " ", line).strip() for line in raw.splitlines()]
        out: list[str] = []
        blank = False
        for line in lines:
            if not line:
                if not blank and out:
                    out.append("")
                blank = True
            else:
                out.append(line)
                blank = False
        return "\n".join(out).strip()


def html_to_text(raw: str) -> str:
    parser = HymnHTML()
    parser.feed(raw)
    return parser.text()


def hymn_url(number: int) -> str:
    folder = f"jwg{number // 100:02d}"
    return f"{HYMN_BASE}{folder}/jwg{number:04d}.html"


def parse_hymn(number: int, raw: str, first_line: str) -> str:
    text = html_to_text(raw)
    lines = [ln for ln in text.splitlines()]
    meter = ""
    body_lines: list[str] = []
    for line in lines:
        if not meter and line and not re.match(r"^\d+\s", line):
            meter = line
            continue
        body_lines.append(line)
    body = "\n".join(body_lines).strip()
    # Preserve stanza breaks: blank line before a numbered stanza after the first.
    rebuilt: list[str] = []
    for line in body.splitlines():
        if re.match(r"^\d+\s", line) and rebuilt and rebuilt[-1] != "":
            rebuilt.append("")
        rebuilt.append(line)
    title = first_line.rstrip(",")
    block = [f"## Hymn {number}", ""]
    if meter:
        block.append(f"*{meter}*")
        block.append("")
    block.append(f"**{title}**")
    block.append("")
    block.append("\n".join(rebuilt).strip())
    block.append("")
    return "\n".join(block)


def extract_preface(toc_html: str) -> str:
    match = re.search(
        r'<A NAME="preface"></A>(.*?)(?:<A NAME="preface2">|<H2><A NAME="preface2")',
        toc_html,
        re.S | re.I,
    )
    if not match:
        # fallback: from PREFACE heading to 1876
        match = re.search(r"PREFACE\.(.*?)1876", toc_html, re.S | re.I)
    if not match:
        raise SystemExit("Could not locate the 1779/1780 hymn preface")
    text = html_to_text("<body>" + match.group(1) + "</body>")
    text = re.sub(r"^PREFACE\.?\s*", "", text, flags=re.I)
    return text.strip()


def build_hymns() -> dict[str, int]:
    toc_path = download("hymn-toc.html", HYMN_TOC)
    toc_html = toc_path.read_text(encoding="latin-1", errors="replace")
    first_lines: dict[int, str] = {}
    for match in re.finditer(
        r'Hymn\s+(\d+)\s*</A>\s*<A HREF="[^"]+"\s*>\s*([^<]+)',
        toc_html,
        re.I,
    ):
        first_lines[int(match.group(1))] = html.unescape(match.group(2)).strip()

    def fetch_one(number: int) -> tuple[int, str]:
        path = download(f"hymn-{number:04d}.html", hymn_url(number))
        raw = path.read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = raw.decode("latin-1")
        return number, text

    hymns: dict[int, str] = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(fetch_one, n) for n in range(1, 526)]
        for fut in as_completed(futures):
            number, raw = fut.result()
            hymns[number] = raw

    preface = extract_preface(toc_html)
    write_md(
        ROOT / "hymns" / "00-preface.md",
        {
            "Title": "Preface to A Collection of Hymns for the Use of the People Called Methodists",
            "Author": "John Wesley",
            "Year": "1779",
            "Edition": "A Collection of Hymns for the Use of the People Called Methodists (1780); electronic text from the 1876 printing hosted by CCEL",
            "Source URL": HYMN_TOC,
            "Public-Domain Basis": "Wesley died in 1791. The preface is dated October 20, 1779. The 1876 printing is pre-1931.",
        },
        "# Preface\n\n" + preface + "\n",
    )

    hymn_count = 0
    for folder, filename, section, title, start, end in HYMN_SECTIONS:
        blocks = [f"# {title}", "", f"*{section} of the 1780 Collection.*", ""]
        for number in range(start, end + 1):
            if number not in hymns:
                raise SystemExit(f"Missing hymn {number}")
            first = first_lines.get(number, f"Hymn {number}")
            blocks.append(parse_hymn(number, hymns[number], first))
            hymn_count += 1
        write_md(
            ROOT / "hymns" / folder / filename,
            {
                "Title": title,
                "Author": "John and Charles Wesley, compiled by John Wesley",
                "Year": "1780",
                "Section": section,
                "Hymns": f"{start}-{end}",
                "Edition": "1780 Collection, as printed in the 1876 Methodist hymnal hosted by CCEL",
                "Source URL": HYMN_TOC,
                "Public-Domain Basis": "The 1780 Collection and the 1876 printing are both pre-1931. Hymns 526 onward belong to later supplements and are omitted.",
            },
            "\n".join(blocks),
        )

    index_lines = [
        "# Index: A Collection of Hymns for the Use of the People Called Methodists",
        "",
        "John Wesley’s 1780 Collection, with the preface dated October 20, 1779.",
        "Wesley described the book as “a little body of experimental and practical divinity.”",
        "The hymns are arranged in his original parts and sections. Hymns 1–525 are included.",
        "",
        "- [Preface (1779)](00-preface.md)",
        "",
        "| Section | Hymns | File |",
        "| --- | --- | --- |",
    ]
    for folder, filename, section, title, start, end in HYMN_SECTIONS:
        index_lines.append(
            f"| {section}: {title} | {start}–{end} | [{filename}]({folder}/{filename}) |"
        )
    index_lines += [
        "",
        "## Well-known hymns",
        "",
        "- Hymn 1, “O for a thousand tongues to sing” — [Part I](01-part-i-introductory/01-exhorting-sinners-to-return-to-god.md)",
        "- Hymn 2, “Come, sinners, to the gospel feast” — [Part I](01-part-i-introductory/01-exhorting-sinners-to-return-to-god.md)",
        "- Hymns of judgment, heaven, and hell — Part I, sections II.4–II.6",
        "- Hymns seeking full redemption — [Part IV, Section VII](04-part-iv-believers/07-seeking-for-full-redemption.md)",
        "- Hymn 525, “Jesu, thou great redeeming Lord” — [Part V](05-part-v-society/03-praying.md)",
        "",
        "See [PROVENANCE.md](../PROVENANCE.md).",
        "",
    ]
    (ROOT / "hymns" / "INDEX.md").write_text("\n".join(index_lines), encoding="utf-8")
    return {"hymns": hymn_count, "sections": len(HYMN_SECTIONS)}


def journal_pdf(volume: int) -> str:
    pdf = download(f"WW_{volume:02d}.pdf", JACKSON.format(volume))
    return clean_pdf_text(pdf_to_text(pdf))


def find_body_marker(text: str, marker: str, start_at: int = 0) -> int:
    pattern = re.compile(rf"(?m)^\s*{re.escape(marker)}\s*$")
    hits = [m.start() for m in pattern.finditer(text) if m.start() >= start_at]
    if not hits:
        # fallback: marker anywhere after start
        idx = text.find(marker, start_at)
        return idx
    # Prefer the later body occurrence when a contents entry exists.
    return hits[-1] if len(hits) > 1 else hits[0]


def build_journal() -> dict[str, int]:
    volumes = {n: journal_pdf(n) for n in (1, 2, 3, 4)}
    # Jackson preface and Wesley's original preface live in volume 1 front matter.
    vol1 = volumes[1]
    preface_start = vol1.find("PREFACE")
    number_i = find_body_marker(vol1, "NUMBER I")
    if preface_start < 0 or number_i < 0:
        raise SystemExit("Could not locate journal preface or Number I")
    preface_body = vol1[preface_start:number_i].strip()
    preface_body = preface_body.replace("Empire’s", "Kempis’s").replace("Empire's", "Kempis's")
    write_md(
        ROOT / "journal" / "00-prefaces.md",
        {
            "Title": "Prefaces to the Journal",
            "Author": "John Wesley; Thomas Jackson",
            "Year": "1872",
            "Edition": "Thomas Jackson, The Works of the Rev. John Wesley, 3rd edition (1872), vol. 1",
            "Source URL": JACKSON.format(1),
            "Public-Domain Basis": "Wesley died in 1791; Jackson’s 1872 edition is pre-1931.",
        },
        "# Prefaces to the Journal\n\n" + preface_body + "\n",
    )

    written = 0
    for volume, marker, filename, title, summary in JOURNAL_SECTIONS:
        text = volumes[volume]
        start = find_body_marker(text, marker)
        if start < 0:
            raise SystemExit(f"Missing {marker} in journal volume {volume}")
        # end at next NUMBER marker in this volume, or end of volume
        later = []
        for other_vol, other_marker, *_rest in JOURNAL_SECTIONS:
            if other_vol == volume:
                pos = find_body_marker(text, other_marker)
                if pos > start:
                    later.append(pos)
        # volume 4 appendices
        for appendix in ("MR. WESLEY’S LAST WILL AND TESTAMENT.", "MR. WESLEY'S LAST WILL AND TESTAMENT."):
            pos = text.find(appendix)
            if pos > start:
                later.append(pos)
        end = min(later) if later else len(text)
        body = text[start:end].strip()
        write_md(
            ROOT / "journal" / filename,
            {
                "Title": title,
                "Author": "John Wesley",
                "Year": "1872",
                "Volume": str(volume),
                "Edition": f"Thomas Jackson, The Works of the Rev. John Wesley, 3rd edition (1872), vol. {volume}",
                "Source URL": JACKSON.format(volume),
                "Public-Domain Basis": "Wesley died in 1791; Jackson’s 1872 edition is pre-1931.",
                "Summary": summary,
            },
            f"# {title}\n\n{body}\n",
        )
        written += 1

    vol4 = volumes[4]
    will_at = vol4.find("LAST WILL AND TESTAMENT")
    if will_at > 0:
        write_md(
            ROOT / "journal" / "22-will-and-deed-of-declaration.md",
            {
                "Title": "Mr. Wesley’s Last Will and Testament, and the Deed of Declaration",
                "Author": "John Wesley",
                "Year": "1872",
                "Edition": "Thomas Jackson, The Works of the Rev. John Wesley, 3rd edition (1872), vol. 4",
                "Source URL": JACKSON.format(4),
                "Public-Domain Basis": "Printed in Jackson’s 1872 journal volume; pre-1931.",
            },
            "# Last Will and Deed of Declaration\n\n" + vol4[will_at:].strip() + "\n",
        )
        written += 1

    index = [
        "# Index: The Journal of John Wesley",
        "",
        "Public-domain text from Thomas Jackson’s 1872 edition of Wesley’s *Works*, volumes 1–4.",
        "The Journal is arranged by Wesley’s published extracts (Numbers I–XXI).",
        "",
        "- [Prefaces](00-prefaces.md)",
        "",
        "## Major theological and historical milestones",
        "",
        "- **Oxford and the Holy Club (1729–1735).** Wesley’s early religious seriousness, methodical devotion, and the Oxford society later nicknamed the Holy Club. See the [prefaces](00-prefaces.md) and the opening of [Number I](01-number-i-1735-1738-georgia.md).",
        "- **Georgia (1735–1738).** Mission to the colony, pastoral trials at Savannah, and the return voyage. [Number I](01-number-i-1735-1738-georgia.md).",
        "- **May 24, 1738, Aldersgate Street.** “I felt my heart strangely warmed.” [Number II](02-number-ii-1738-aldersgate.md).",
        "- **Bristol field preaching (1739).** Wesley follows Whitefield into open-air preaching. [Number III](03-number-iii-1738-1739.md).",
        "- **Societies, class meetings, and the first Conference.** Ordering of the revival. [Number IV](04-number-iv-1739-1741.md) and following extracts.",
        "- **The 1760s perfection revival.** Pastoral testing of claims to entire sanctification. [Number XII](12-number-xii-1760-1762.md).",
        "- **American Methodism (1784).** Ordinations and settlement of the American work. [Number XX](20-number-xx-1782-1786.md).",
        "- **Last years.** [Number XXI](21-number-xxi-1786-1790.md), with the [Will and Deed of Declaration](22-will-and-deed-of-declaration.md).",
        "",
        "## Extracts",
        "",
        "| File | Period |",
        "| --- | --- |",
    ]
    for _volume, _marker, filename, title, summary in JOURNAL_SECTIONS:
        index.append(f"| [{title}]({filename}) | {summary} |")
    index += ["", "See [PROVENANCE.md](../PROVENANCE.md).", ""]
    (ROOT / "journal" / "INDEX.md").write_text("\n".join(index), encoding="utf-8")
    return {"journal_files": written + 1}


def slugify(text: str) -> str:
    text = text.lower()
    text = text.replace("—", " ").replace("–", " ")
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")[:60] or "letter"


def parse_letters(text: str, start_number: int) -> list[dict[str, str]]:
    matches = list(LETTER_HEAD.finditer(text))
    # Drop contents-page matches that occur before the first real letter.
    start_at = 0
    for i, match in enumerate(matches):
        roman = match.group(1)
        if VALID_ROMAN.fullmatch(roman) and roman_to_int(roman) == start_number:
            start_at = i
            break
    matches = matches[start_at:]
    letters: list[dict[str, str]] = []
    last_recipient = ""
    expected = start_number
    for i, match in enumerate(matches):
        roman = match.group(1)
        parsed = roman_to_int(roman) if VALID_ROMAN.fullmatch(roman) else None
        # Jackson’s letters run in strict numerical order. A few PDF headers
        # misread the Roman numeral; keep document order when that happens.
        if parsed == expected:
            number = parsed
        else:
            number = expected
        expected = number + 1
        recipient = re.sub(r"\s+", " ", match.group(2)).strip().rstrip(".")
        if recipient.lower() in {"to the same", "to the same."}:
            recipient_label = last_recipient or "the same correspondent"
        else:
            recipient_label = recipient[3:].strip() if recipient.lower().startswith("to ") else recipient
            last_recipient = recipient_label
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        # Stop volume 13 letters before miscellaneous writings if they leak in.
        cut = re.search(r"(?m)^\s*(?:OTHER LETTERS AND WRITINGS|MODERN CHRISTIANITY)\b", body)
        if cut:
            body = body[: cut.start()].strip()
        date = ""
        date_match = re.search(
            r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}",
            body[:400],
        )
        if date_match:
            date = date_match.group(0)
        elif re.search(r"\b(1[6-7]\d{2})\b", body[:200]):
            date = re.search(r"\b(1[6-7]\d{2})\b", body[:200]).group(1)
        letters.append(
            {
                "number": str(number),
                "roman": match.group(1),
                "recipient": recipient_label,
                "date": date,
                "body": body,
            }
        )
    return letters


def build_letters() -> dict[str, int]:
    all_letters: list[dict[str, str]] = []
    for volume in (12, 13):
        pdf = download(f"WW_{volume:02d}.pdf", JACKSON.format(volume))
        text = clean_pdf_text(pdf_to_text(pdf))
        parsed = parse_letters(text, 1 if volume == 12 else 662)
        for item in parsed:
            item["volume"] = str(volume)
            item["source"] = JACKSON.format(volume)
        all_letters.extend(parsed)

    # Keep first occurrence of each number, in numeric order.
    by_number: dict[int, dict[str, str]] = {}
    for item in all_letters:
        num = int(item["number"])
        if num not in by_number and item["body"]:
            by_number[num] = item
    numbers = sorted(by_number)
    if not numbers:
        raise SystemExit("No letters parsed")

    out_dir = ROOT / "letters"
    if out_dir.exists():
        for old in out_dir.rglob("*.md"):
            old.unlink()

    for num in numbers:
        item = by_number[num]
        filename = f"{num:04d}-{slugify(item['recipient'])}.md"
        item["file"] = filename
        title = f"Letter {num}: To {item['recipient']}"
        write_md(
            out_dir / filename,
            {
                "Title": title,
                "Author": "John Wesley",
                "Letter": str(num),
                "Recipient": item["recipient"],
                "Date": item["date"] or "undated in source heading",
                "Edition": f"Thomas Jackson, The Works of the Rev. John Wesley, 3rd edition (1872), vol. {item['volume']}",
                "Source URL": item["source"],
                "Public-Domain Basis": "Wesley died in 1791; Jackson’s 1872 edition is pre-1931. Jackson’s editorial notes marked EDIT. are retained.",
            },
            f"# {title}\n\n{item['body']}\n",
        )

    key_letters = [
        (1, "Early letter to his father, Samuel Wesley, from Oxford."),
        (5, "Letter to his mother, Susanna Wesley, on spiritual counsel."),
        (None, "Letters to his brother Charles on doctrine, marriage, and the work of God."),
        (None, "Letters to George Whitefield on Calvinism and catholic love."),
        (None, "Letters to women correspondents such as Miss Bishop, Miss Ritchie, and Lady Maxwell on holiness and pastoral care."),
        (None, "Letters to American Methodists, including Francis Asbury and Freeborn Garrettson."),
        (923, "Late letter to Jasper Winscom, near the end of Wesley’s correspondence."),
    ]
    # Resolve a few concrete files by recipient keywords.
    def find_file(predicate) -> str | None:
        for num in numbers:
            item = by_number[num]
            if predicate(item):
                return item["file"]
        return None

    highlights = [
        ("To his father", find_file(lambda it: "father" in it["recipient"].lower())),
        ("To his mother", find_file(lambda it: "mother" in it["recipient"].lower())),
        ("To his brother Charles", find_file(lambda it: "brother charles" in it["recipient"].lower() or it["recipient"].lower() == "charles wesley")),
        ("To George Whitefield", find_file(lambda it: "whitefield" in it["recipient"].lower())),
        ("To William Law", find_file(lambda it: re.search(r"\blaw\b", it["recipient"].lower()) is not None)),
        ("To Lady Maxwell", find_file(lambda it: "maxwell" in it["recipient"].lower())),
        ("To Miss Bolton", find_file(lambda it: "bolton" in it["recipient"].lower())),
        ("To Francis Asbury", find_file(lambda it: "asbury" in it["recipient"].lower())),
        ("To Freeborn Garrettson", find_file(lambda it: "garrettson" in it["recipient"].lower())),
        ("To Adam Clarke", find_file(lambda it: "adam clarke" in it["recipient"].lower())),
    ]

    index = [
        "# Index: Letters of John Wesley",
        "",
        f"Public-domain letters from Thomas Jackson’s 1872 *Works*, volumes 12 and 13.",
        f"**Letters included:** {len(numbers)} (Jackson numbering {numbers[0]}–{numbers[-1]}).",
        "",
        "Each file begins with metadata: letter number, recipient, date when the source gives it, edition, and source URL.",
        "",
        "## Key theological and pastoral letters",
        "",
    ]
    for label, filename in highlights:
        if filename:
            index.append(f"- [{label}]({filename})")
        else:
            index.append(f"- {label} — see the numbered files below.")
    index += [
        "",
        "These letters show Wesley as pastor, director of the societies, and defender of justification by faith, the witness of the Spirit, and holiness of heart.",
        "",
        "## Complete list",
        "",
        "| No. | Recipient | Date | File |",
        "| ---: | --- | --- | --- |",
    ]
    for num in numbers:
        item = by_number[num]
        index.append(
            f"| {num} | {item['recipient']} | {item['date'] or '—'} | [{item['file']}]({item['file']}) |"
        )
    index += ["", "See [PROVENANCE.md](../PROVENANCE.md).", ""]
    (out_dir / "INDEX.md").write_text("\n".join(index), encoding="utf-8")
    return {"letters": len(numbers), "first": numbers[0], "last": numbers[-1]}


class SimpleHTML(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self._skip = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style"}:
            self._skip = True
        if tag in {"p", "br", "div", "h1", "h2", "h3", "h4", "li", "tr", "blockquote"}:
            self.parts.append("\n")
        if tag in {"h1", "h2", "h3"}:
            self.parts.append("\n## ")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"}:
            self._skip = False
        if tag in {"p", "div", "h1", "h2", "h3", "h4", "li", "blockquote"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self.parts.append(data)

    def text(self) -> str:
        raw = html.unescape("".join(self.parts))
        raw = raw.replace("\xa0", " ")
        lines = [re.sub(r"[ \t]+", " ", line).strip() for line in raw.splitlines()]
        out: list[str] = []
        blank = False
        for line in lines:
            if line in {"The GOSPEL TRUTH", "HOME | FINNEY LIFE | FINNEY WORKS | TEXT INDEX | SUBJECT INDEX | GLOSSARY | BOOKS STORE"}:
                continue
            if not line:
                if not blank and out:
                    out.append("")
                blank = True
            else:
                out.append(line)
                blank = False
        return "\n".join(out).strip()


def build_heritage() -> dict[str, int]:
    heritage = ROOT / "heritage"
    heritage.mkdir(parents=True, exist_ok=True)

    # Fletcher
    fletcher_dir = heritage / "fletcher-checks"
    for filename, title, year, url, summary in FLETCHER_PAGES:
        path = download(filename.replace(".md", ".htm"), url)
        raw = path.read_bytes()
        try:
            html_text = raw.decode("utf-8")
        except UnicodeDecodeError:
            html_text = raw.decode("latin-1")
        parser = SimpleHTML()
        parser.feed(html_text)
        body = parser.text()
        # Drop site banner leftovers and keep Fletcher’s own title page.
        marker = re.search(
            r"(?:FIRST|SECOND|THIRD|A FOURTH|FOURTH|FIFTH)\s+CHECK\s+TO\s+ANTINOMIANISM",
            body,
            re.I,
        )
        if marker:
            body = body[marker.start():]
        body = body.replace("HOME | FINNEY LIFE | FINNEY WORKS | TEXT INDEX | SUBJECT INDEX | GLOSSARY | BOOKS STORE", "").strip()
        write_md(
            fletcher_dir / filename,
            {
                "Title": title,
                "Author": "John Fletcher",
                "Year": year,
                "Edition": "Public-domain transcription of Fletcher’s Checks; underlying work published 1771–1775",
                "Source URL": url,
                "Public-Domain Basis": "John Fletcher died in 1785. The Checks were published 1771–1775. The transcription follows a pre-1931 public-domain printing.",
                "Summary": summary,
            },
            f"# {title}\n\n{body}\n",
        )

    # Watson
    watson_path = download("watson-institutes.txt", WATSON_TXT)
    watson = watson_path.read_text(encoding="utf-8", errors="replace")
    watson = watson.replace("\u00a0", " ")
    # Drop SermonIndex download header, keep from preface.
    start = watson.rfind("PREFACE TO THE NEW EDITION")
    if start < 0:
        start = watson.rfind("PART FIRST")
    end = watson.rfind("Source: https://sermonindex.net")
    if end < 0:
        end = len(watson)
    watson_body = watson[start:end].strip()
    cleaned_lines = []
    for line in watson_body.splitlines():
        if re.fullmatch(r"=+", line.strip()):
            continue
        if re.match(r"\s*CHAPTER\s+\d+:\s+\d+\.", line):
            continue
        cleaned_lines.append(line)
    watson_body = "\n".join(cleaned_lines)
    parts = [
        ("01-evidences.md", "Part First: Evidences of the Divine Authority of the Holy Scriptures", "PART FIRST"),
        ("02-doctrines.md", "Part Second: Doctrines of the Holy Scriptures", "PART SECOND"),
        ("03-morals.md", "Part Third: The Morals of Christianity", "PART THIRD"),
        ("04-institutions.md", "Part Fourth: The Institutions of Christianity", "PART FOURTH"),
    ]
    # Preface file
    first_part = watson_body.rfind("PART FIRST")
    preface = watson_body[:first_part].strip() if first_part > 0 else ""
    if preface:
        write_md(
            heritage / "watson-institutes" / "00-prefaces.md",
            {
                "Title": "Prefaces to Theological Institutes",
                "Author": "Richard Watson; J. McClintock",
                "Year": "1850",
                "Edition": "McClintock edition of Watson’s Theological Institutes, preface dated 1850",
                "Source URL": WATSON_TXT,
                "Public-Domain Basis": "Watson died in 1833. The 1850 McClintock preface is pre-1931.",
            },
            "# Prefaces\n\n" + preface + "\n",
        )
    markers = []
    for filename, title, marker in parts:
        idx = watson_body.rfind(marker)
        markers.append((idx, filename, title))
    markers = [m for m in markers if m[0] >= 0]
    markers.sort()
    for i, (idx, filename, title) in enumerate(markers):
        end_idx = markers[i + 1][0] if i + 1 < len(markers) else len(watson_body)
        write_md(
            heritage / "watson-institutes" / filename,
            {
                "Title": title,
                "Author": "Richard Watson",
                "Year": "1823-1829",
                "Edition": "Public-domain text of Theological Institutes, McClintock edition",
                "Source URL": WATSON_TXT,
                "Public-Domain Basis": "Richard Watson died in 1833. The Institutes were published 1823–1829. This electronic text follows a pre-1931 edition.",
            },
            f"# {title}\n\n" + watson_body[idx:end_idx].strip() + "\n",
        )

    # Pope
    for volume, url in POPE_PDFS:
        pdf = download(f"pope-vol{volume}.pdf", url)
        text = clean_pdf_text(pdf_to_text(pdf))
        # The electronic file repeats a combined table of contents; start at the volume body.
        starts = [
            text.find("CHRISTIAN Theology is the science"),
            text.find("THE discussion of Providence"),
            text.rfind("CHRISTIAN SONSHIP"),
        ]
        start = next((pos for pos in starts if pos >= 0), 0)
        if volume == 3:
            prose = text.find("THE Christian privilege of Sonship")
            if prose > 0:
                start = prose
        if start > 0:
            text = text[start:]
        write_md(
            heritage / "pope-compendium" / f"volume-0{volume}.md",
            {
                "Title": f"A Compendium of Christian Theology, Volume {volume}",
                "Author": "William Burt Pope",
                "Year": "1875-1879",
                "Edition": "Public-domain electronic text of Pope’s Compendium, second edition tradition (1877/1879)",
                "Source URL": url,
                "Public-Domain Basis": "William Burt Pope died in 1903. The Compendium was published 1875–1879. This transcription is of a pre-1931 edition.",
            },
            f"# A Compendium of Christian Theology, Volume {volume}\n\n{text}\n",
        )

    index = """# Index: Classic Wesleyan Heritage

Clean public-domain texts of orthodox pre-1931 Wesleyan theologians and commentators.

## John Fletcher, Checks to Antinomianism (1771–1775)

Wesley’s designated theological defender. These Checks answer Calvinian and Antinomian attacks on the 1770 Minutes and defend justification, works, and perseverance in a Wesleyan frame.

| Work | File |
| --- | --- |
| First Check | [01-first-check.md](fletcher-checks/01-first-check.md) |
| Second Check | [02-second-check.md](fletcher-checks/02-second-check.md) |
| Third Check | [03-third-check.md](fletcher-checks/03-third-check.md) |
| Fourth Check | [04-fourth-check.md](fletcher-checks/04-fourth-check.md) |
| Fifth Check, Part First | [05-fifth-check-part-1.md](fletcher-checks/05-fifth-check-part-1.md) |
| Fifth Check, Part Second | [06-fifth-check-part-2.md](fletcher-checks/06-fifth-check-part-2.md) |

## Richard Watson, Theological Institutes (1823–1829)

The first major Methodist systematic theology: evidences, doctrines, morals, and institutions.

| Part | File |
| --- | --- |
| Prefaces | [00-prefaces.md](watson-institutes/00-prefaces.md) |
| Part First: Evidences | [01-evidences.md](watson-institutes/01-evidences.md) |
| Part Second: Doctrines | [02-doctrines.md](watson-institutes/02-doctrines.md) |
| Part Third: Morals | [03-morals.md](watson-institutes/03-morals.md) |
| Part Fourth: Institutions | [04-institutions.md](watson-institutes/04-institutions.md) |

## William Burt Pope, A Compendium of Christian Theology (1875–1879)

A mature Wesleyan dogmatics covering theology, sin, redemption, sanctification, the Church, and last things.

| Volume | File |
| --- | --- |
| Volume 1 | [volume-01.md](pope-compendium/volume-01.md) |
| Volume 2 | [volume-02.md](pope-compendium/volume-02.md) |
| Volume 3 | [volume-03.md](pope-compendium/volume-03.md) |

## Not included

Nathanael Burwash, *Wesley’s Doctrinal Standards* (1881), is public domain, but the available full-text files are unusable OCR. It is omitted under the quality gate. See [PROVENANCE.md](../PROVENANCE.md).

See also [PROVENANCE.md](../PROVENANCE.md).
"""
    (heritage / "INDEX.md").write_text(index, encoding="utf-8")
    return {
        "fletcher": len(FLETCHER_PAGES),
        "watson_parts": 5,
        "pope_volumes": 3,
    }


def main() -> None:
    print("Building hymns...")
    hymn_stats = build_hymns()
    print(" ", hymn_stats)
    print("Building journal...")
    journal_stats = build_journal()
    print(" ", journal_stats)
    print("Building letters...")
    letter_stats = build_letters()
    print(" ", letter_stats)
    print("Building heritage...")
    heritage_stats = build_heritage()
    print(" ", heritage_stats)
    print("Wave 3 build complete.")


if __name__ == "__main__":
    main()
