#!/usr/bin/env python3
"""Build ot-notes/ (John Wesley, Explanatory Notes Upon the Old Testament, 1765).

Primary source: CCEL ThML, https://www.ccel.org/ccel/wesley/notes.xml (DC.Rights: Public Domain).
The CCEL ThML omits Wesley's notes on 2 Samuel 24; those are transcribed from the 1765
Bristol edition (William Pine), Internet Archive scan, volume 2, pages 1072-1076.
Output mirrors nt-notes/.
"""
from __future__ import annotations
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SRC = Path("/workspace/wesley-ot-notes/notes.xml")
SUPP = Path("/workspace/wesley-ot-notes/2samuel24.md")
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/workspace/wesley-ot-notes/ot-notes")

SOURCE_URL = "https://www.ccel.org/ccel/wesley/notes.xml"
EDITION = "Explanatory Notes Upon the Old Testament (1765); CCEL public-domain ThML of Wesley's Notes on the Bible"
PD = "Wesley died in 1791; CCEL marks this electronic edition Public Domain."
SUPP_URL = "https://archive.org/details/per_explanatory-notes-upon-the-old-testament_john-wesley-ma_1765_2"
SUPP_EDITION = "Explanatory Notes Upon the Old Testament (Bristol: William Pine, 1765), vol. 2, pp. 1072-1076; transcribed from the Internet Archive scan because the CCEL ThML omits this chapter"
SUPP_PD = "Wesley died in 1791; the 1765 edition was printed in Wesley's lifetime and is public domain."

BOOKS = [
    ("01-genesis", "Genesis", 50, "Creation, the fall, the promise to Abraham, and God's providence over the patriarchs."),
    ("02-exodus", "Exodus", 40, "Deliverance from Egypt, the Passover, the law given at Sinai, and the tabernacle."),
    ("03-leviticus", "Leviticus", 27, "Sacrifices, priesthood, holiness, and atonement pointing to Christ."),
    ("04-numbers", "Numbers", 36, "Israel in the wilderness, unbelief, and God's faithfulness to his covenant."),
    ("05-deuteronomy", "Deuteronomy", 34, "The law repeated, the call to love and obey God, and the death of Moses."),
    ("06-joshua", "Joshua", 24, "Entrance into Canaan, Joshua as a type of Christ, and choosing to serve the Lord."),
    ("07-judges", "Judges", 21, "Israel's cycles of sin, oppression, and deliverance under the judges."),
    ("08-ruth", "Ruth", 4, "Providence, redemption, and Ruth the Moabitess in the line of David and Christ."),
    ("09-1-samuel", "1 Samuel", 31, "Samuel, Saul's rejection, and David anointed king."),
    ("10-2-samuel", "2 Samuel", 24, "David's reign, his sin and repentance, and the covenant with David."),
    ("11-1-kings", "1 Kings", 22, "Solomon, the temple, the divided kingdom, and Elijah."),
    ("12-2-kings", "2 Kings", 25, "Elisha, the fall of Israel and Judah, and the captivity."),
    ("13-1-chronicles", "1 Chronicles", 29, "Genealogies, David's reign, and preparations for the temple."),
    ("14-2-chronicles", "2 Chronicles", 36, "The kings of Judah, reformations, and the captivity."),
    ("15-ezra", "Ezra", 10, "The return from captivity, rebuilding the temple, and reform."),
    ("16-nehemiah", "Nehemiah", 13, "Rebuilding Jerusalem's walls, reading the law, and covenant renewal."),
    ("17-esther", "Esther", 10, "Providence preserving the Jews through Esther."),
    ("18-job", "Job", 42, "Patience in affliction, the mystery of providence, and Job as a type of Christ."),
    ("19-psalms", "Psalms", 150, "Prayer, repentance, trust, praise, and the Messiah in David's songs."),
    ("20-proverbs", "Proverbs", 31, "The fear of the Lord, wisdom, and Christ the eternal Wisdom."),
    ("21-ecclesiastes", "Ecclesiastes", 12, "The vanity of earthly things and the true happiness of fearing God."),
    ("22-song-of-solomon", "Song of Solomon", 8, "The love between Christ and his church."),
    ("23-isaiah", "Isaiah", 66, "Judgment and comfort, the suffering servant, and the gospel promises."),
    ("24-jeremiah", "Jeremiah", 52, "Calls to repentance, the new covenant, and judgment on Jerusalem."),
    ("25-lamentations", "Lamentations", 5, "Grief over Jerusalem and hope in God's mercies."),
    ("26-ezekiel", "Ezekiel", 48, "The watchman, the new heart, the dry bones, and the glory of the Lord."),
    ("27-daniel", "Daniel", 12, "Faithfulness in exile, the kingdoms of the world, and the kingdom of God."),
    ("28-hosea", "Hosea", 14, "God's faithful love toward backsliding Israel and the call to return."),
    ("29-joel", "Joel", 3, "Repentance, the day of the Lord, and the pouring out of the Spirit."),
    ("30-amos", "Amos", 9, "Justice, judgment on the nations, and the raising up of David's tabernacle."),
    ("31-obadiah", "Obadiah", 1, "Judgment on Edom's pride and deliverance on Mount Zion."),
    ("32-jonah", "Jonah", 4, "God's mercy to repentant Nineveh and his patience with his prophet."),
    ("33-micah", "Micah", 7, "Judgment, the ruler born in Bethlehem, and doing justly, loving mercy."),
    ("34-nahum", "Nahum", 3, "The Lord is good, a strong hold in the day of trouble, and Nineveh's fall."),
    ("35-habakkuk", "Habakkuk", 3, "The just shall live by faith, and joy in God amid trouble."),
    ("36-zephaniah", "Zephaniah", 3, "The day of the Lord, and God rejoicing over his people with singing."),
    ("37-haggai", "Haggai", 2, "Rebuilding the temple, and the desire of all nations."),
    ("38-zechariah", "Zechariah", 14, "Visions of restoration, the Branch, and the fountain opened for sin."),
    ("39-malachi", "Malachi", 4, "The messenger of the covenant, the Sun of righteousness, and faithful worship."),
]

ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}

def local(t): return t.split("}")[-1]

def roman_to_int(s):
    s = s.strip()
    if s.isdigit():
        return int(s)
    if not s or not re.fullmatch(r"[IVXLC]+", s):
        return None
    tot = 0; prev = 0
    for ch in reversed(s):
        v = ROMAN[ch]
        tot += -v if v < prev else v
        prev = max(prev, v)
    return tot

def collapse_ws(s):
    return re.sub(r"\s+", " ", s).strip()

def inner_text(el):
    parts = []
    def walk(node, in_italic=False):
        tag = local(node.tag)
        italic = in_italic or tag in {"i", "em"}
        if node.text:
            parts.append("*" + node.text + "*" if italic and node.text.strip() else node.text)
        for child in list(node):
            walk(child, italic)
            if child.tail:
                parts.append("*" + child.tail + "*" if italic and child.tail.strip() else child.tail)
    walk(el)
    text = collapse_ws("".join(parts))
    text = re.sub(r"\*+", "*", text).replace("* *", " ")
    return text

def render(elements):
    out = []
    for el in elements:
        tag = local(el.tag)
        if tag == "scripCom":
            continue
        if tag in {"h1", "h2", "h3", "h4"}:
            title = collapse_ws("".join(el.itertext()))
            if roman_to_int(title) is not None or title == "PREFACE":
                continue
            out.append(title)
            out.append("")
            continue
        if tag == "p":
            text = inner_text(el)
            if not text:
                continue
            cls = el.attrib.get("class", "")
            if cls.startswith("List"):
                indent = "  " * (int(cls[-1]) - 1) if cls[-1].isdigit() else ""
                out.append(indent + "- " + text)
            else:
                m = re.match(r"^(\d+(?:\s*,\s*\d+)*)\.\s+(.*)$", text)
                if m:
                    out.append("**" + m.group(1) + ".** " + m.group(2))
                else:
                    out.append(text)
            out.append("")
            continue
        if tag in {"div", "div2", "div3", "div4", "div5"}:
            nested = render(list(el))
            if nested:
                out.append(nested)
            continue
        raise SystemExit("Unexpected tag " + tag)
    return "\n".join(out).strip() + "\n"

def yaml_escape(value):
    if any(ch in value for ch in ":#{}[]&*!|>'\"%@" + chr(96)):
        return '"' + value.replace('"', '\\"') + '"'
    return value

def write_md(path, meta, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["---"] + [k + ": " + yaml_escape(v) for k, v in meta.items()] + ["---", "", body.strip() + "\n"]
    path.write_text("\n".join(lines), encoding="utf-8")

def meta_for(title, book, chapter, supp=False):
    return {
        "Title": title,
        "Author": "John Wesley",
        "Book": book,
        "Chapter": chapter,
        "Year": "1765",
        "Edition": SUPP_EDITION if supp else EDITION,
        "Source URL": SUPP_URL if supp else SOURCE_URL,
        "Public-Domain Basis": SUPP_PD if supp else PD,
    }

def fname(n, book):
    return ("%03d.md" if book == "Psalms" else "%02d.md") % n

def main():
    root = ET.parse(SRC).getroot()
    ot = next(d for d in root.iter() if local(d.tag) == "div1" and d.attrib.get("id") == "ii")
    div2s = [d for d in ot if local(d.tag) == "div2"]
    preface = div2s[0]
    books = div2s[1:]
    assert len(books) == 39, len(books)

    preface_md = render(list(preface))
    pm = meta_for("Preface to Explanatory Notes Upon the Old Testament", "Preface", "Preface")
    pm["Public-Domain Basis"] = "Wesley died in 1791; the 1765 work and CCEL electronic edition are marked Public Domain. Original publication and source edition are prior to 1931."
    write_md(OUT / "00-preface.md", pm, "# Preface to Explanatory Notes Upon the Old Testament\n\n" + preface_md)

    index = ["# Index: Explanatory Notes Upon the Old Testament", "",
             "John Wesley, *Explanatory Notes Upon the Old Testament* (1765).",
             "Unabridged public-domain notes from the CCEL ThML edition.", "",
             "- [Preface](00-preface.md)", "",
             "| # | Book | Chapters | Wesleyan highlights |",
             "| --- | --- | --- | --- |"]
    total = 0
    for (folder, book, expected, highlight), d2 in zip(BOOKS, books):
        intro_parts = [c for c in d2 if local(c.tag) == "p"]
        intro_md = render(intro_parts) if intro_parts else None
        chapters = {}
        for d3 in [c for c in d2 if local(c.tag) == "div3"]:
            title = d3.attrib.get("title", "")
            if title.lower().startswith("introduction"):
                assert intro_md is None, book
                intro_md = render(list(d3))
                continue
            if title.startswith("Commentary on"):
                n = 1
            else:
                n = roman_to_int(title)
            if n is None:
                raise SystemExit("Unrecognized div3 title %r in %s" % (title, book))
            if book == "Proverbs" and n == 10:
                kids = list(d3)
                com = [k for k in kids if local(k.tag) == "div4" and (k.attrib.get("title") or "").lower().startswith("commentary")]
                assert len(com) == 1
                head = []
                for k in kids:
                    if k is com[0]:
                        break
                    head.append(k)
                current = 10
                buckets = {10: []}
                for p in list(com[0]):
                    t = collapse_ws("".join(p.itertext()))
                    m = roman_to_int(t) if re.fullmatch(r"[IVXLC]+", t) else None
                    if m and 11 <= m <= 30:
                        current = m
                        buckets[current] = []
                        continue
                    buckets[current].append(p)
                chapters[10] = (render(head) + "\n" + render(buckets[10])).strip() + "\n"
                for k in range(11, 31):
                    if k not in buckets:
                        raise SystemExit("Proverbs %d not found" % k)
                    chapters[k] = render(buckets[k])
                continue
            chapters[n] = render(list(d3))
        if book == "2 Samuel" and 24 not in chapters:
            chapters[24] = SUPP.read_text(encoding="utf-8").strip() + "\n"
        missing = [i for i in range(1, expected + 1) if i not in chapters]
        extra = [i for i in chapters if i > expected or i < 1]
        if missing or extra:
            raise SystemExit("%s: missing %s extra %s" % (book, missing, extra))
        bdir = OUT / folder
        has_intro = intro_md is not None
        if has_intro:
            write_md(bdir / "00-introduction.md", meta_for("Introduction to " + book, book, "Introduction"),
                     "# Introduction to " + book + "\n\n" + intro_md)
        for n in range(1, expected + 1):
            nav = []
            if n > 1:
                nav.append("[Previous chapter](" + fname(n - 1, book) + ")")
            nav.append("[" + book + " introduction](00-introduction.md)" if has_intro else "[Notes index](../INDEX.md)")
            if n < expected:
                nav.append("[Next chapter](" + fname(n + 1, book) + ")")
            supp = book == "2 Samuel" and n == 24
            body = "# " + book + " " + str(n) + "\n\n" + " · ".join(nav) + "\n\n" + chapters[n]
            write_md(bdir / fname(n, book), meta_for("Notes on " + book + " " + str(n), book, str(n), supp), body)
        total += expected
        intro_link = " · [Introduction](" + folder + "/00-introduction.md)" if has_intro else ""
        index.append("| " + folder[:2] + " | [" + book + "](" + folder + "/" + fname(1, book) + ")" + intro_link + " | " + str(expected) + " | " + highlight + " |")
        print(folder, "intro" if has_intro else "NO INTRO", len(chapters))
    index += ["", "## How to use these notes", "",
              "Open a book introduction for Wesley's outline, then read chapter files in order.",
              "Each chapter file contains Wesley's unabridged notes for that chapter.",
              "",
              "## Notes on the source", "",
              "- The CCEL ThML edition omits Wesley's notes on 2 Samuel 24. That chapter is supplied from the 1765 edition (William Pine, Bristol), volume 2, pages 1072-1076, as scanned on the Internet Archive: [1765 edition, vol. 2](https://archive.org/details/per_explanatory-notes-upon-the-old-testament_john-wesley-ma_1765_2).",
              "- In the CCEL ThML, the notes on Proverbs 11-30 are placed inside the chapter 10 section. They are separated here into their own chapter files.",
              "- Psalms chapter files use three-digit names (001.md to 150.md); other books use two-digit names, as in nt-notes/.",
              "",
              "See [LIBRARY_GUIDE.md](../LIBRARY_GUIDE.md) and [PROVENANCE.md](../PROVENANCE.md).", ""]
    (OUT / "INDEX.md").write_text("\n".join(index), encoding="utf-8")
    print("chapters", total)

if __name__ == "__main__":
    main()
