#!/usr/bin/env python3
"""Download, convert, and index the public-domain 1872 Jackson edition of
John Wesley's Sermons on Several Occasions (141 sermons).

Source: Christian Classics Ethereal Library ThML XML
https://www.ccel.org/ccel/wesley/sermons.xml
Rights: Public Domain (CCEL DC.Rights). Underlying text is the 1872
Thomas Jackson edition.
"""

from __future__ import annotations

import json
import re
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

from summaries import SUMMARIES

ROOT = Path(__file__).resolve().parents[1]
SERMONS_DIR = ROOT / "sermons"
INDEX_DIR = ROOT / "index"
SOURCE_DIR = ROOT / "scripts" / ".cache"
XML_URL = "https://www.ccel.org/ccel/wesley/sermons.xml"
XML_PATH = SOURCE_DIR / "sermons.xml"
CCEL_HTML = "https://www.ccel.org/ccel/wesley/sermons.{id}.html"
EDITION_NOTE = (
    "Public domain. Text from the 1872 Thomas Jackson edition of John Wesley's "
    "*Sermons on Several Occasions*, as published electronically by the Christian "
    "Classics Ethereal Library (CCEL). Wesley died in 1791; the Jackson edition "
    "was published in 1872."
)

# Canonical Jackson numbering, titles, and scripture (cross-checked against
# CCEL's Number Index and Wesley Center Online's Jackson table).
CANON = [
    (1, "Salvation by Faith", "Ephesians 2:8"),
    (2, "The Almost Christian", "Acts 26:28"),
    (3, "Awake, Thou That Sleepest", "Ephesians 5:14"),
    (4, "Scriptural Christianity", "Ezekiel 33:4; Acts 4:31"),
    (5, "Justification by Faith", "Romans 4:5"),
    (6, "The Righteousness of Faith", "Romans 10:5-8"),
    (7, "The Way to the Kingdom", "Mark 1:15"),
    (8, "The First-Fruits of the Spirit", "Romans 8:1"),
    (9, "The Spirit of Bondage and of Adoption", "Romans 8:15"),
    (10, "The Witness of the Spirit, Discourse I", "Romans 8:16"),
    (11, "The Witness of the Spirit, Discourse II", "Romans 8:16"),
    (12, "The Witness of Our Own Spirit", "2 Corinthians 1:12"),
    (13, "On Sin in Believers", "2 Corinthians 5:17"),
    (14, "The Repentance of Believers", "Mark 1:15"),
    (15, "The Great Assize", "Romans 14:10"),
    (16, "The Means of Grace", "Malachi 3:7"),
    (17, "The Circumcision of the Heart", "Romans 2:29"),
    (18, "The Marks of the New Birth", "John 3:8"),
    (19, "The Great Privilege of Those That Are Born of God", "1 John 3:9"),
    (20, "The Lord Our Righteousness", "Jeremiah 23:6"),
    (21, "Upon Our Lord's Sermon on the Mount, Discourse I", "Matthew 5:1-4"),
    (22, "Upon Our Lord's Sermon on the Mount, Discourse II", "Matthew 5:5-7"),
    (23, "Upon Our Lord's Sermon on the Mount, Discourse III", "Matthew 5:8-12"),
    (24, "Upon Our Lord's Sermon on the Mount, Discourse IV", "Matthew 5:13-16"),
    (25, "Upon Our Lord's Sermon on the Mount, Discourse V", "Matthew 5:17-20"),
    (26, "Upon Our Lord's Sermon on the Mount, Discourse VI", "Matthew 6:1-15"),
    (27, "Upon Our Lord's Sermon on the Mount, Discourse VII", "Matthew 6:16-18"),
    (28, "Upon Our Lord's Sermon on the Mount, Discourse VIII", "Matthew 6:19-23"),
    (29, "Upon Our Lord's Sermon on the Mount, Discourse IX", "Matthew 6:24-34"),
    (30, "Upon Our Lord's Sermon on the Mount, Discourse X", "Matthew 7:1-12"),
    (31, "Upon Our Lord's Sermon on the Mount, Discourse XI", "Matthew 7:13-14"),
    (32, "Upon Our Lord's Sermon on the Mount, Discourse XII", "Matthew 7:15-20"),
    (33, "Upon Our Lord's Sermon on the Mount, Discourse XIII", "Matthew 7:21-27"),
    (34, "The Original, Nature, Properties, and Use of the Law", "Romans 7:12"),
    (35, "The Law Established through Faith, Discourse I", "Romans 3:31"),
    (36, "The Law Established through Faith, Discourse II", "Romans 3:31"),
    (37, "The Nature of Enthusiasm", "Acts 26:24"),
    (38, "A Caution against Bigotry", "Mark 9:38-39"),
    (39, "Catholic Spirit", "2 Kings 10:15"),
    (40, "Christian Perfection", "Philippians 3:12"),
    (41, "Wandering Thoughts", "2 Corinthians 10:5"),
    (42, "Satan's Devices", "2 Corinthians 2:11"),
    (43, "The Scripture Way of Salvation", "Ephesians 2:8"),
    (44, "Original Sin", "Genesis 6:5"),
    (45, "The New Birth", "John 3:7"),
    (46, "The Wilderness State", "John 16:22"),
    (47, "Heaviness through Manifold Temptations", "1 Peter 1:6"),
    (48, "Self-Denial", "Luke 9:23"),
    (49, "The Cure of Evil-Speaking", "Matthew 18:15-17"),
    (50, "The Use of Money", "Luke 16:9"),
    (51, "The Good Steward", "Luke 16:2"),
    (52, "The Reformation of Manners", "Psalm 94:16"),
    (53, "On the Death of the Rev. Mr. George Whitefield", "Numbers 23:10"),
    (54, "On Eternity", "Psalm 90:2"),
    (55, "On the Trinity", "1 John 5:7"),
    (56, "God's Approbation of His Works", "Genesis 1:31"),
    (57, "On the Fall of Man", "Genesis 3:19"),
    (58, "On Predestination", "Romans 8:29-30"),
    (59, "God's Love to Fallen Man", "Romans 5:15"),
    (60, "The General Deliverance", "Romans 8:19-22"),
    (61, "The Mystery of Iniquity", "2 Thessalonians 2:7"),
    (62, "The End of Christ's Coming", "1 John 3:8"),
    (63, "The General Spread of the Gospel", "Isaiah 11:9"),
    (64, "The New Creation", "Revelation 21:5"),
    (65, "The Duty of Reproving Our Neighbour", "Leviticus 19:17"),
    (66, "The Signs of the Times", "Matthew 16:3"),
    (67, "On Divine Providence", "Luke 12:7"),
    (68, "The Wisdom of God's Counsels", "Romans 11:33"),
    (69, "The Imperfection of Human Knowledge", "1 Corinthians 13:9"),
    (70, "The Case of Reason Impartially Considered", "1 Corinthians 14:20"),
    (71, "Of Good Angels", "Hebrews 1:14"),
    (72, "Of Evil Angels", "Ephesians 6:12"),
    (73, "Of Hell", "Mark 9:48"),
    (74, "Of the Church", "Ephesians 4:1-6"),
    (75, "On Schism", "1 Corinthians 12:25"),
    (76, "On Perfection", "Hebrews 6:1"),
    (77, "Spiritual Worship", "1 John 5:20"),
    (78, "Spiritual Idolatry", "1 John 5:21"),
    (79, "On Dissipation", "1 Corinthians 7:35"),
    (80, "On Friendship with the World", "James 4:4"),
    (81, "In What Sense We Are to Leave the World", "2 Corinthians 6:17-18"),
    (82, "On Temptation", "1 Corinthians 10:13"),
    (83, "On Patience", "James 1:4"),
    (84, "The Important Question", "Matthew 16:26"),
    (85, "On Working Out Our Own Salvation", "Philippians 2:12-13"),
    (86, "A Call to Backsliders", "Psalm 77:7-8"),
    (87, "The Danger of Riches", "1 Timothy 6:9"),
    (88, "On Dress", "1 Peter 3:3-4"),
    (89, "The More Excellent Way", "1 Corinthians 12:31"),
    (90, "An Israelite Indeed", "John 1:47"),
    (91, "On Charity", "1 Corinthians 13:1-3"),
    (92, "On Zeal", "Galatians 4:18"),
    (93, "On Redeeming the Time", "Ephesians 5:16"),
    (94, "On Family Religion", "Joshua 24:15"),
    (95, "On the Education of Children", "Proverbs 22:6"),
    (96, "On Obedience to Parents", "Colossians 3:20"),
    (97, "On Obedience to Pastors", "Hebrews 13:17"),
    (98, "On Visiting the Sick", "Matthew 25:36"),
    (99, "The Reward of the Righteous", "Matthew 25:34"),
    (100, "On Pleasing All Men", "Romans 15:2"),
    (101, "The Duty of Constant Communion", "Luke 22:19"),
    (102, "Of Former Times", "Ecclesiastes 7:10"),
    (103, "What Is Man?", "Psalm 8:3-4"),
    (104, "On Attending the Church Service", "1 Samuel 2:17"),
    (105, "On Conscience", "2 Corinthians 1:12"),
    (106, "On Faith", "Hebrews 11:6"),
    (107, "On God's Vineyard", "Isaiah 5:4"),
    (108, "On Riches", "Matthew 19:24"),
    (109, "What Is Man?", "Psalm 8:4"),
    (110, "On the Discoveries of Faith", "Hebrews 11:1"),
    (111, "On the Omnipresence of God", "Jeremiah 23:24"),
    (112, "The Rich Man and Lazarus", "Luke 16:31"),
    (113, "Walking by Sight and Walking by Faith", "2 Corinthians 5:7"),
    (114, "The Unity of the Divine Being", "Mark 12:32"),
    (115, "The Ministerial Office", "Hebrews 5:4"),
    (116, "Causes of the Inefficacy of Christianity", "Jeremiah 8:22"),
    (117, "On Knowing Christ after the Flesh", "2 Corinthians 5:16"),
    (118, "On a Single Eye", "Matthew 6:22-23"),
    (119, "On Worldly Folly", "Luke 12:20"),
    (120, "On the Wedding Garment", "Matthew 22:12"),
    (121, "Human Life a Dream", "Psalm 73:20"),
    (122, "On Faith", "Hebrews 11:1"),
    (123, "The Deceitfulness of the Human Heart", "Jeremiah 17:9"),
    (124, "The Heavenly Treasure in Earthen Vessels", "2 Corinthians 4:7"),
    (125, "On Living without God", "Ephesians 2:12"),
    (126, "On the Danger of Increasing Riches", "Psalm 62:10"),
    (127, "The Trouble and Rest of Good Men", "Job 3:17"),
    (128, "Free Grace", "Romans 8:32"),
    (129, "The Cause and Cure of Earthquakes", "Psalm 46:8"),
    (130, "National Sins and Miseries", "2 Samuel 24:17"),
    (131, "The Late Work of God in North America", "Ezekiel 1:16"),
    (132, "On Laying the Foundation of the New Chapel", "Numbers 23:23"),
    (133, "On the Death of the Rev. Mr. John Fletcher", "Psalm 37:37"),
    (134, "True Christianity Defended", "Isaiah 1:21"),
    (135, "On Mourning for the Dead", "2 Samuel 12:23"),
    (136, "On Corrupting the Word of God", "2 Corinthians 2:17"),
    (137, "On the Resurrection of the Dead", "1 Corinthians 15:35"),
    (138, "On Grieving the Holy Spirit", "Ephesians 4:30"),
    (139, "On Love", "1 Corinthians 13:3"),
    (140, "On Public Diversions", "Amos 3:6"),
    (141, "On the Holy Spirit", "2 Corinthians 3:17"),
]

# Scripture books as they appear in CANON, used for the scripture index order.
BOOK_ORDER = [
    "Genesis", "Exodus", "Leviticus", "Numbers", "Joshua", "1 Samuel", "2 Samuel",
    "1 Kings", "2 Kings", "Job", "Psalm", "Proverbs", "Ecclesiastes", "Isaiah",
    "Jeremiah", "Ezekiel", "Amos", "Malachi",
    "Matthew", "Mark", "Luke", "John", "Acts", "Romans", "1 Corinthians",
    "2 Corinthians", "Galatians", "Ephesians", "Philippians", "Colossians",
    "2 Thessalonians", "1 Timothy", "Hebrews", "James", "1 Peter", "1 John",
    "Revelation",
]

# Explicit theme assignments grounded in titles and well-known sermon content.
# Additional keyword themes are added later from the sermon text.
THEME_MAP: dict[str, list[int]] = {
    "Prevenient Grace": [1, 5, 43, 44, 58, 59, 85, 110, 128],
    "Justification & Faith": [1, 5, 6, 7, 20, 35, 36, 43, 106, 110, 113, 122, 128],
    "New Birth": [2, 18, 19, 45],
    "Witness of the Spirit / Assurance": [10, 11, 12, 105],
    "Sanctification & Christian Perfection": [13, 14, 17, 40, 43, 76, 83, 89],
    "Means of Grace": [16, 101, 104],
    "Sermon on the Mount": list(range(21, 34)),
    "Catholic Spirit": [4, 38, 39, 74, 75, 100],
    "Social Holiness & Stewardship": [
        4, 24, 49, 50, 51, 52, 65, 87, 88, 98, 99, 108, 126, 130
    ],
    "Temptation & Spiritual Warfare": [9, 41, 42, 46, 47, 72, 82],
    "Original Sin & Human Nature": [44, 57, 103, 109, 123],
    "Trinity, God, and Creation": [54, 55, 56, 67, 68, 111, 114],
    "Last Things": [15, 60, 63, 64, 73, 112, 121, 127, 137],
    "Church, Ministry, and Worship": [16, 74, 75, 77, 97, 101, 104, 107, 115, 132],
    "Practical Holiness": [
        17, 37, 48, 78, 79, 80, 81, 84, 88, 90, 91, 92, 93, 102, 118, 119, 120, 125, 140
    ],
    "Family, Education, and Pastoral Care": [94, 95, 96, 97, 98, 135],
    "Repentance and Awakening": [3, 7, 8, 9, 14, 86],
    "Occasional and Historical Sermons": [53, 66, 99, 127, 129, 130, 131, 132, 133, 134],
}

KEYWORD_THEMES = [
    ("Prevenient Grace", [r"preventing grace", r"prevenient", r"free grace"]),
    ("Justification & Faith", [r"\bjustif", r"faith alone", r"righteousness of faith"]),
    ("New Birth", [r"new birth", r"born of God", r"born again"]),
    ("Witness of the Spirit / Assurance", [r"witness of the Spirit", r"Spirit itself beareth witness"]),
    ("Sanctification & Christian Perfection", [r"sanctif", r"Christian perfection", r"perfect love"]),
    ("Means of Grace", [r"means of grace", r"Lord's supper", r"constant communion"]),
    ("Catholic Spirit", [r"catholic spirit", r"bigotry"]),
    ("Social Holiness & Stewardship", [r"steward", r"use of money", r"evil.speaking", r"visiting the sick"]),
    ("Temptation & Spiritual Warfare", [r"temptation", r"Satan", r"evil angels", r"devices"]),
]


def local(tag: str) -> str:
    return tag.split("}")[-1] if "}" in tag else tag


def slugify(title: str) -> str:
    text = unicodedata.normalize("NFKD", title)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    text = text.replace("&", " and ")
    text = text.replace("'", "").replace("'", "").replace("'", "")
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text


def collapse(text: str) -> str:
    text = text.replace("\xa0", " ").replace("\u2009", " ")
    text = text.replace("\r", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", " ", text)
    return text.strip()


def scripture_book(scripture: str) -> str:
    first = scripture.split(";")[0].strip()
    m = re.match(r"^((?:[123] )?[A-Za-z]+)", first)
    return m.group(1) if m else first


BOOK_ABBR = {
    "gen": "Genesis", "ge": "Genesis",
    "ex": "Exodus", "exod": "Exodus",
    "lev": "Leviticus", "le": "Leviticus",
    "num": "Numbers", "nu": "Numbers",
    "josh": "Joshua", "jos": "Joshua",
    "1 sam": "1 Samuel", "1sa": "1 Samuel",
    "2 sam": "2 Samuel", "2sa": "2 Samuel",
    "1 kings": "1 Kings", "2 kings": "2 Kings", "2 ki": "2 Kings",
    "job": "Job",
    "ps": "Psalm", "psa": "Psalm", "psalm": "Psalm",
    "prov": "Proverbs", "pr": "Proverbs",
    "eccles": "Ecclesiastes", "ecc": "Ecclesiastes", "ec": "Ecclesiastes",
    "isa": "Isaiah", "is": "Isaiah",
    "jer": "Jeremiah", "je": "Jeremiah",
    "ezek": "Ezekiel", "eze": "Ezekiel",
    "amos": "Amos", "am": "Amos",
    "mal": "Malachi",
    "matt": "Matthew", "mat": "Matthew", "mt": "Matthew",
    "mark": "Mark", "mk": "Mark",
    "luke": "Luke", "lu": "Luke",
    "john": "John", "jn": "John",
    "acts": "Acts", "ac": "Acts",
    "rom": "Romans", "romans": "Romans", "ro": "Romans",
    "1 cor": "1 Corinthians", "1co": "1 Corinthians",
    "2 cor": "2 Corinthians", "2co": "2 Corinthians",
    "gal": "Galatians", "ga": "Galatians",
    "eph": "Ephesians", "ephesians": "Ephesians",
    "phil": "Philippians", "php": "Philippians",
    "col": "Colossians",
    "2 thess": "2 Thessalonians", "2th": "2 Thessalonians",
    "1 tim": "1 Timothy", "1ti": "1 Timothy",
    "heb": "Hebrews", "hebrews": "Hebrews",
    "jam": "James", "james": "James", "jas": "James",
    "1 pet": "1 Peter", "1pe": "1 Peter",
    "1 john": "1 John", "1jn": "1 John",
    "rev": "Revelation",
}


def expand_citation(cite: str) -> str:
    cite = cite.strip().rstrip(".")
    cite = cite.replace("–", "-").replace("—", "-")
    m = re.match(r"^((?:[123]\s+)?[A-Za-z]+)\.?\s+(.+)$", cite)
    if not m:
        return cite
    book_raw, rest = m.group(1), m.group(2)
    key = book_raw.lower().replace(".", "")
    book = BOOK_ABBR.get(key, book_raw)
    rest = rest.replace("–", "-").replace("—", "-")
    rest = re.sub(r"\s+", "", rest)
    rest = rest.replace(",", "-")
    rest = rest.replace(":", ":", 1) if rest.count(":") > 1 and "-" not in rest else rest
    return f"{book} {rest}"


def download_xml() -> None:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    if XML_PATH.exists() and XML_PATH.stat().st_size > 1_000_000:
        return
    req = urllib.request.Request(
        XML_URL,
        headers={"User-Agent": "JohnWesleyTeachingsTheology/1.0 (public-domain archive)"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    XML_PATH.write_bytes(data)


def is_editorial_note(text: str) -> bool:
    t = text.lower()
    return bool(
        re.search(r"text (from|of) the 1872", t)
        or t.strip() in {"text from 1872 edition", "text of the 1872 ed."}
    )


def looks_like_occasion(text: str) -> bool:
    t = text.strip()
    if not t or is_editorial_note(t):
        return False
    starters = (
        "preached",
        "written",
        "first published",
        "this sermon was",
        "originally published",
        "to the reader",
        "advertisement",
    )
    low = t.lower()
    return any(low.startswith(s) or s in low[:80] for s in starters) or bool(
        re.search(r"\b(1[6-8]\d{2}|on sunday|before the university)\b", low)
    )


class Converter:
    def __init__(self) -> None:
        self.notes: list[str] = []

    def add_note(self, text: str) -> str:
        text = collapse(text)
        if not text or is_editorial_note(text):
            return ""
        self.notes.append(text)
        n = len(self.notes)
        return f"[^{n}]"

    def inline(self, el: ET.Element) -> str:
        parts: list[str] = []
        if el.text:
            parts.append(el.text)
        for child in list(el):
            tag = local(child.tag)
            if tag == "note":
                marker = self.add_note("".join(child.itertext()))
                if marker:
                    parts.append(marker)
                if child.tail:
                    parts.append(child.tail)
                continue
            if tag in {"i", "em"}:
                inner = self.inline(child).strip()
                parts.append(f"*{inner}*" if inner else "")
            elif tag in {"b", "strong"}:
                inner = self.inline(child).strip()
                parts.append(f"**{inner}**" if inner else "")
            elif tag == "br":
                parts.append("\n")
            elif tag == "span":
                inner = self.inline(child)
                cls = child.attrib.get("class", "")
                if cls in {"Greek", "Hebrew"} and inner.strip():
                    parts.append(f"*{inner.strip()}*")
                else:
                    parts.append(inner)
            elif tag in {"scripRef", "a", "scripCom"}:
                parts.append(self.inline(child) if list(child) or child.text else (child.text or ""))
                if not list(child) and child.text is None:
                    parts.append("".join(child.itertext()))
            else:
                parts.append(self.inline(child) if (child.text or list(child)) else "".join(child.itertext()))
            if child.tail:
                parts.append(child.tail)
        return "".join(parts)

    def block_text(self, el: ET.Element) -> str:
        return collapse(self.inline(el))

    def verse_md(self, el: ET.Element) -> str:
        lines = []
        for child in el:
            if local(child.tag) == "l":
                line = collapse(self.inline(child))
                if line:
                    lines.append(f"> {line}  ")
        if not lines:
            text = self.block_text(el)
            return f"> {text}" if text else ""
        return "\n".join(lines)

    def table_md(self, el: ET.Element) -> str:
        rows = []
        for tr in el:
            if local(tr.tag) != "tr":
                continue
            cells = []
            for td in tr:
                if local(td.tag) in {"td", "th"}:
                    cells.append(self.block_text(td).replace("|", "\\|"))
            if cells:
                rows.append(cells)
        if not rows:
            return ""
        width = max(len(r) for r in rows)
        for r in rows:
            while len(r) < width:
                r.append("")
        header = rows[0]
        out = [
            "| " + " | ".join(header) + " |",
            "| " + " | ".join(["---"] * width) + " |",
        ]
        for r in rows[1:]:
            out.append("| " + " | ".join(r) + " |")
        return "\n".join(out)


OUTLINE_RE = re.compile(
    r"^(?:I{1,3}|IV|VI{0,3}|IX|X{1,3}|XI{0,3}|XIV|XV)\.\s+\S",
    re.I,
)
SHORT_HEADING_RE = re.compile(
    r"^(?:First|Secondly|Thirdly|Fourthly|Fifthly|Lastly)[,.]?\s*$",
    re.I,
)


def extract_occasion(sermon: ET.Element, conv: Converter) -> str:
    bits: list[str] = []
    for child in list(sermon):
        tag = local(child.tag)
        if tag == "h2":
            # notes inside headings
            for note in child.findall("note"):
                txt = collapse("".join(note.itertext()))
                if txt and not is_editorial_note(txt) and not txt.startswith("["):
                    bits.append(txt)
            heading = collapse("".join(
                t for t in child.itertext()
            ))
            # drop the note text from heading if duplicated
            heading_wo_notes = heading
            for note in child.findall("note"):
                heading_wo_notes = heading_wo_notes.replace(
                    collapse("".join(note.itertext())), ""
                )
            heading_wo_notes = collapse(heading_wo_notes)
            heading_wo_notes = re.sub(
                r"^Sermon\s+\d+\s*", "", heading_wo_notes, flags=re.I
            )
            heading_wo_notes = re.sub(
                r"\[?\(?text (from|of) the 1872[^\]\)]*[\]\)]?",
                "",
                heading_wo_notes,
                flags=re.I,
            )
            heading_wo_notes = collapse(heading_wo_notes)
            if looks_like_occasion(heading_wo_notes):
                bits.append(heading_wo_notes)
        elif tag == "p":
            break
    # unique, preserve order
    seen = set()
    out = []
    for b in bits:
        key = b.lower()
        if key not in seen:
            seen.add(key)
            out.append(b)
    return " ".join(out).strip()


def heading_lines(sermon: ET.Element, title: str) -> list[str]:
    lines = []
    for child in list(sermon):
        if local(child.tag) == "p":
            break
        if local(child.tag) != "h2":
            continue
        raw = collapse("".join(child.itertext()))
        raw = re.sub(r"^Sermon\s+\d+\s*", "", raw, flags=re.I)
        raw = re.sub(
            r"\[?\(?text (from|of) the 1872[^\]\)]*[\]\)]?",
            "",
            raw,
            flags=re.I,
        )
        raw = collapse(raw)
        if not raw:
            continue
        if raw.lower() == title.lower():
            continue
        if looks_like_occasion(raw) and len(raw) > 40:
            continue
        # skip near-duplicate of canonical title
        if slugify(raw) == slugify(title):
            continue
        lines.append(raw)
    return lines


def convert_sermon(sermon: ET.Element, number: int, title: str, scripture: str) -> dict:
    conv = Converter()
    occasion = extract_occasion(sermon, conv)
    extra_heads = heading_lines(sermon, title)
    source_id = sermon.attrib.get("id", "")
    source_url = CCEL_HTML.format(id=source_id)

    body_parts: list[str] = []
    quotes: list[str] = []
    cites: list[str] = []

    children = [c for c in list(sermon) if local(c.tag) != "scripCom"]
    # Drop the opening title headings; keep later section headings such as Sermon 52.
    trimmed = []
    seen_body = False
    for c in children:
        if local(c.tag) == "h2" and not seen_body:
            continue
        if local(c.tag) in {"p", "h3", "verse", "table"}:
            seen_body = True
        trimmed.append(c)
    children = trimmed
    idx = 0
    # Opening sequence: Scripture quotation paragraph(s) followed by citation heading(s).
    while idx < len(children):
        tag = local(children[idx].tag)
        nxt = local(children[idx + 1].tag) if idx + 1 < len(children) else ""
        if tag == "p" and nxt == "h3":
            text = conv.block_text(children[idx])
            if text:
                quotes.append(text.strip("“”\"* "))
            idx += 1
            continue
        if tag == "h3" and (not cites or (idx > 0 and local(children[idx - 1].tag) == "p" and quotes)):
            # citation immediately after an opening quotation
            if quotes and len(cites) < len(quotes):
                cites.append(conv.block_text(children[idx]))
                idx += 1
                continue
        break

    for child in children[idx:]:
        tag = local(child.tag)
        if tag == "h2":
            text = conv.block_text(child)
            if text:
                body_parts.append(f"## {text}")
            continue
        if tag == "h3":
            text = conv.block_text(child)
            if text:
                body_parts.append(f"**{text}**")
            continue
        if tag == "p":
            cls = child.attrib.get("class", "")
            text = conv.block_text(child)
            if not text:
                continue
            if cls == "footnote":
                conv.notes.append(text)
                body_parts.append(f"[^{len(conv.notes)}]")
                continue
            if OUTLINE_RE.match(text) and len(text) < 220:
                body_parts.append(f"## {text}")
            elif SHORT_HEADING_RE.match(text):
                body_parts.append(f"### {text}")
            else:
                body_parts.append(text)
        elif tag == "verse":
            md = conv.verse_md(child)
            if md:
                body_parts.append(md)
        elif tag == "table":
            md = conv.table_md(child)
            if md:
                body_parts.append(md)
        elif tag in {"div", "div3"}:
            inner = collapse("".join(child.itertext()))
            if inner:
                body_parts.append(inner)
        else:
            text = conv.block_text(child)
            if text:
                body_parts.append(text)

    filename = f"{number:03d}-{slugify(title)}.md"
    rel = f"sermons/{filename}"
    if cites:
        expanded = [expand_citation(c) for c in cites if c]
        # Keep the traditional Isaiah 1:21 preaching text when the source citation is mistyped.
        if number == 134:
            scripture = "Isaiah 1:21"
        elif expanded:
            scripture = "; ".join(expanded)

    md_lines = [
        f"# Sermon {number} — {title}",
        "",
        f"- **Number:** {number}",
        f"- **Title:** {title}",
        f"- **Scripture:** {scripture}",
        f"- **Scripture book:** {scripture_book(scripture)}",
    ]
    if occasion:
        md_lines.append(f"- **Occasion / date:** {occasion}")
    md_lines.extend(
        [
            f"- **Source:** [{source_url}]({source_url})",
            f"- **Edition:** {EDITION_NOTE}",
            "",
            "---",
            "",
        ]
    )
    for h in extra_heads:
        if h.lower() not in {title.lower(), f"sermon {number}"}:
            md_lines.append(f"*{h}*")
            md_lines.append("")
    for i, quote in enumerate(quotes):
        md_lines.append(f"> {quote}")
        md_lines.append("")
        if i < len(cites) and cites[i]:
            md_lines.append(f"**{cites[i]}**")
            md_lines.append("")
    if not quotes:
        for cite in cites:
            md_lines.append(f"**{cite}**")
            md_lines.append("")
    md_lines.append("\n\n".join(body_parts).strip())
    md_lines.append("")
    if conv.notes:
        md_lines.append("")
        md_lines.append("---")
        md_lines.append("")
        md_lines.append("## Notes")
        md_lines.append("")
        for i, note in enumerate(conv.notes, 1):
            md_lines.append(f"[^{i}]: {note}")
            md_lines.append("")

    text = "\n".join(md_lines).rstrip() + "\n"
    # body word count excludes metadata header
    body_only = text.split("---", 1)[-1]
    word_count = len(re.findall(r"[A-Za-z0-9’']+", body_only))

    return {
        "number": number,
        "title": title,
        "scripture": scripture,
        "scripture_book": scripture_book(scripture),
        "occasion": occasion,
        "source_url": source_url,
        "file": rel,
        "filename": filename,
        "word_count": word_count,
        "markdown": text,
        "body_parts": body_parts,
        "quote": quotes[0] if quotes else "",
    }


def first_sentences(text: str, n: int = 2) -> str:
    text = collapse(text)
    parts = re.split(r"(?<=[.!?])\s+", text)
    chosen = []
    for p in parts:
        if len(p) < 20:
            continue
        chosen.append(p)
        if len(chosen) >= n:
            break
    return " ".join(chosen).strip()


def extract_outline(body_parts: list[str]) -> list[str]:
    outline = []
    for p in body_parts:
        raw = p[3:] if p.startswith("## ") else p
        if OUTLINE_RE.match(raw) and len(raw) < 240:
            outline.append(raw.rstrip(" ;:—-"))
    return outline[:4]


def make_summary(item: dict) -> str:
    curated = SUMMARIES.get(item["number"])
    if curated:
        return curated
    paras = [p for p in item["body_parts"] if not p.startswith("#") and not p.startswith(">") and not p.startswith("|")]
    thesis = ""
    for p in paras:
        cleaned = re.sub(r"^\d+\.\s*", "", p)
        if len(cleaned) > 100:
            thesis = first_sentences(cleaned, 2)
            break
    if not thesis and paras:
        thesis = first_sentences(paras[0], 2)
    outline = extract_outline(item["body_parts"])
    title = item["title"]
    scripture = item["scripture"]
    if outline:
        heads = "; ".join(outline)
        summary = (
            f"On {scripture}, Wesley’s “{title}” teaches: {thesis} "
            f"He organizes the discourse under these heads: {heads}."
        )
    else:
        summary = (
            f"On {scripture}, Wesley’s “{title}” teaches: {thesis}"
        )
    summary = collapse(summary)
    if len(summary) > 520:
        summary = summary[:517].rsplit(" ", 1)[0] + "…"
    return summary


def assign_themes(item: dict, body_text: str) -> list[str]:
    themes = []
    n = item["number"]
    for theme, nums in THEME_MAP.items():
        if n in nums:
            themes.append(theme)
    if not themes:
        themes.append("Practical Holiness")
    # keep stable unique order
    seen = set()
    out = []
    for t in themes:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def convert_preface(div: ET.Element) -> str:
    conv = Converter()
    parts = [
        "# Preface to *Sermons on Several Occasions*",
        "",
        "- **Author:** John Wesley",
        "- **Source:** [https://www.ccel.org/ccel/wesley/sermons.iv.html](https://www.ccel.org/ccel/wesley/sermons.iv.html)",
        f"- **Edition:** {EDITION_NOTE}",
        "",
        "---",
        "",
    ]
    for child in list(div):
        tag = local(child.tag)
        if tag == "h1":
            continue
        if tag == "h2":
            text = conv.block_text(child)
            if text:
                parts.append(f"## {text}")
                parts.append("")
        elif tag == "p":
            text = conv.block_text(child)
            if text:
                parts.append(text)
                parts.append("")
        else:
            text = conv.block_text(child)
            if text:
                parts.append(text)
                parts.append("")
    if conv.notes:
        parts.append("## Notes")
        parts.append("")
        for i, note in enumerate(conv.notes, 1):
            parts.append(f"[^{i}]: {note}")
            parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def write_indexes(catalog: list[dict]) -> None:
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    (INDEX_DIR / "sermon-catalog.json").write_text(
        json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # SERMON_INDEX.md
    lines = [
        "# Sermon Index",
        "",
        "Complete numbered catalog of John Wesley’s *Sermons on Several Occasions* "
        "(Thomas Jackson edition, 1872). Each entry links to the full public-domain text.",
        "",
        f"**Total sermons:** {len(catalog)}",
        "",
        "| No. | Title | Scripture | Words | Summary |",
        "| ---: | --- | --- | ---: | --- |",
    ]
    for s in catalog:
        summary = s["summary"].replace("|", "\\|")
        lines.append(
            f"| {s['number']} | [{s['title']}](../{s['file']}) | {s['scripture']} | "
            f"{s['word_count']} | {summary} |"
        )
    lines.append("")
    (INDEX_DIR / "SERMON_INDEX.md").write_text("\n".join(lines), encoding="utf-8")

    # SCRIPTURE_INDEX.md
    by_book: dict[str, list[dict]] = defaultdict(list)
    for s in catalog:
        books = []
        for part in s["scripture"].split(";"):
            books.append(scripture_book(part.strip()))
        for book in books:
            if s not in by_book[book]:
                by_book[book].append(s)
    slines = [
        "# Scripture Index",
        "",
        "Wesley’s sermons arranged by the biblical book of the preaching text. "
        "Old Testament books appear first, then New Testament books from Matthew through Revelation.",
        "",
    ]
    ot_done = False
    nt_started = False
    for book in BOOK_ORDER:
        sermons = by_book.get(book)
        if not sermons:
            continue
        if book == "Matthew" and not nt_started:
            slines.append("## New Testament")
            slines.append("")
            nt_started = True
        elif not ot_done and book not in {
            "Matthew", "Mark", "Luke", "John", "Acts", "Romans", "1 Corinthians",
            "2 Corinthians", "Galatians", "Ephesians", "Philippians", "Colossians",
            "2 Thessalonians", "1 Timothy", "Hebrews", "James", "1 Peter", "1 John",
            "Revelation",
        }:
            if not any(l.startswith("## Old Testament") for l in slines):
                slines.append("## Old Testament")
                slines.append("")
            ot_done = True
        slines.append(f"### {book}")
        slines.append("")
        for s in sermons:
            slines.append(
                f"- **{s['scripture']}** — [{s['number']}. {s['title']}](../{s['file']})"
            )
        slines.append("")

    # any leftover books
    for book, sermons in sorted(by_book.items()):
        if book not in BOOK_ORDER:
            slines.append(f"### {book}")
            slines.append("")
            for s in sermons:
                slines.append(
                    f"- **{s['scripture']}** — [{s['number']}. {s['title']}](../{s['file']})"
                )
            slines.append("")
    (INDEX_DIR / "SCRIPTURE_INDEX.md").write_text("\n".join(slines), encoding="utf-8")

    # THEMES_INDEX.md
    by_theme: dict[str, list[dict]] = defaultdict(list)
    for s in catalog:
        for t in s["themes"]:
            by_theme[t].append(s)
    tlines = [
        "# Themes Index",
        "",
        "A thematic guide to Wesley’s sermons, grouped by major Wesleyan doctrines "
        "and pastoral concerns. A sermon may appear under more than one heading.",
        "",
    ]
    preferred = list(THEME_MAP.keys())
    extras = [t for t in by_theme if t not in preferred]
    for theme in preferred + extras:
        sermons = by_theme.get(theme)
        if not sermons:
            continue
        tlines.append(f"## {theme}")
        tlines.append("")
        for s in sermons:
            tlines.append(
                f"- [{s['number']}. {s['title']}](../{s['file']}) — {s['scripture']}. {s['summary']}"
            )
        tlines.append("")
    (INDEX_DIR / "THEMES_INDEX.md").write_text("\n".join(tlines), encoding="utf-8")


def write_readme(catalog: list[dict]) -> None:
    standard = [s for s in catalog if s["number"] <= 44]
    published = [s for s in catalog if s["number"] <= 53]
    total_words = sum(s["word_count"] for s in catalog)
    lines = [
        "# John Wesley Teachings & Theology",
        "",
        "All things John Wesley for teaching.",
        "",
        "This repository is a public-domain study archive of John Wesley’s sermons, "
        "prepared for quick theological reference. It contains the complete 1872 "
        "Thomas Jackson edition of *Sermons on Several Occasions*: **141 sermons**, "
        "each stored as unabridged Markdown.",
        "",
        f"- **Sermons:** {len(catalog)}",
        f"- **Approximate word count:** {total_words:,}",
        "- **Primary source:** [CCEL, *Sermons on Several Occasions*](https://www.ccel.org/ccel/wesley/sermons)",
        "- **Edition:** Thomas Jackson, 1872 (public domain)",
        "- **Also consulted for numbering and titles:** [Wesley Center Online, 1872 edition](https://wesley.nnu.edu/john-wesley/the-sermons-of-john-wesley-1872-edition/), [Wikisource](https://en.wikisource.org/wiki/Sermons_on_Several_Occasions)",
        "",
        "## Quick links",
        "",
        "- [Sermon catalog (Markdown)](index/SERMON_INDEX.md)",
        "- [Sermon catalog (JSON)](index/sermon-catalog.json)",
        "- [Scripture index](index/SCRIPTURE_INDEX.md)",
        "- [Themes index](index/THEMES_INDEX.md)",
        "- [Wesley’s Preface](sermons/000-preface.md)",
        "",
        "## Standard Sermons",
        "",
        "Methodist usage commonly treats **Sermons 1–44** as the Standard Sermons "
        "(the doctrinal sermons Wesley published in 1746–1760). Sermons 1–53 are the "
        "discourses Wesley himself collected in the four-volume *Sermons on Several Occasions*. "
        "Sermons 54–141 were gathered later and printed in the Jackson edition.",
        "",
        "### Sermons 1–44",
        "",
    ]
    for s in standard:
        lines.append(f"- [{s['number']}. {s['title']}]({s['file']}) — {s['scripture']}")
    lines.extend(["", "### Sermons 45–53 (Wesley’s published collection)", ""])
    for s in published:
        if s["number"] >= 45:
            lines.append(f"- [{s['number']}. {s['title']}]({s['file']}) — {s['scripture']}")
    lines.extend(
        [
            "",
            "## Folder layout",
            "",
            "```",
            "sermons/                 Full sermon texts (001–141) plus Wesley’s Preface",
            "index/sermon-catalog.json  Machine-readable catalog",
            "index/SERMON_INDEX.md      Numbered table with summaries",
            "index/SCRIPTURE_INDEX.md   Sermons grouped by Bible book",
            "index/THEMES_INDEX.md      Sermons grouped by doctrine and theme",
            "scripts/                   Reproducible download, conversion, and verification",
            "```",
            "",
            "## How the files are organized",
            "",
            "Each sermon file begins with metadata (number, title, Scripture, occasion "
            "when the source gives it, source URL, and a public-domain edition note), "
            "then the complete sermon text. Headings, numbered paragraphs, poetry, "
            "and notes from the source are preserved.",
            "",
            "## Public-domain attribution",
            "",
            "John Wesley (1703–1791). *Sermons on Several Occasions*. Edited by Thomas Jackson. "
            "London: Wesleyan Conference Office, 1872. Electronic text: Christian Classics "
            "Ethereal Library, https://www.ccel.org/ccel/wesley/sermons. CCEL identifies the "
            "electronic edition as Public Domain. This repository redistributes that "
            "public-domain text for teaching and study, with formatting converted to Markdown.",
            "",
            "Later scholarly collections, such as the Bicentennial edition, print additional "
            "Wesley sermons that are not part of this 141-sermon Jackson corpus. Those modern "
            "editions are not included here.",
            "",
            "A few sermons in the Jackson collection were written by other authors and "
            "included among Wesley’s published discourses (for example, Sermon 3, "
            "“Awake, Thou That Sleepest,” by Charles Wesley). They are retained because "
            "they belong to the 141-sermon Jackson corpus.",
            "",
            "## Rebuild",
            "",
            "```bash",
            "python3 scripts/build_corpus.py",
            "python3 scripts/verify_corpus.py",
            "```",
            "",
        ]
    )
    (ROOT / "README.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    download_xml()
    tree = ET.parse(XML_PATH)
    body = tree.getroot().find("ThML.body")
    if body is None:
        raise SystemExit("ThML.body not found")

    SERMONS_DIR.mkdir(parents=True, exist_ok=True)
    INDEX_DIR.mkdir(parents=True, exist_ok=True)

    # Preface
    for div in body:
        if local(div.tag) == "div1" and div.attrib.get("title") == "Preface":
            (SERMONS_DIR / "000-preface.md").write_text(convert_preface(div), encoding="utf-8")
            break

    sermons = [
        e for e in body.iter() if local(e.tag) == "div2" and e.attrib.get("type") == "sermon"
    ]
    if len(sermons) != 141:
        raise SystemExit(f"Expected 141 sermons, found {len(sermons)}")

    catalog = []
    for sermon, (number, title, scripture) in zip(sermons, CANON):
        item = convert_sermon(sermon, number, title, scripture)
        body_text = "\n".join(item["body_parts"])
        item["summary"] = make_summary(item)
        item["themes"] = assign_themes(item, body_text)
        (SERMONS_DIR / item["filename"]).write_text(item["markdown"], encoding="utf-8")
        catalog.append(
            {
                "number": item["number"],
                "title": item["title"],
                "scripture": item["scripture"],
                "scripture_book": item["scripture_book"],
                "file": item["file"],
                "word_count": item["word_count"],
                "themes": item["themes"],
                "summary": item["summary"],
                "occasion": item["occasion"],
                "source_url": item["source_url"],
            }
        )
        print(f"wrote {item['file']} ({item['word_count']} words)")

    write_indexes(catalog)
    write_readme(catalog)
    print(f"done: {len(catalog)} sermons")


if __name__ == "__main__":
    main()
