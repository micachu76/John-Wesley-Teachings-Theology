# Greek New Testament: original-language editions

Eight Greek editions of the New Testament, in the original Greek, one Markdown file per chapter. Each edition has all 27 books and 260 chapters, in book folders `01-matthew` through `27-revelation`, the same names used in [`nt-notes/`](../nt-notes/INDEX.md). Verses are numbered in bold, for example `**1**`. Morphology, Strong's numbers, lemmas, and apparatus notes have been removed.

The New Testament was written in Greek. These are editions of that Greek text, not translations.

## The Textus Receptus and Wesley

The **Textus Receptus** ("received text") is the printed Greek tradition that stands behind the King James Version of 1611 and behind **John Wesley's *Explanatory Notes Upon the New Testament* (1755)**. Wesley translated from the Greek, and the Greek text printed with his Notes follows the Textus Receptus. Two Textus Receptus editions are included here: Stephanus (Robert Estienne) 1550 and Scrivener 1894. Scrivener's edition was prepared to show the Greek text underlying the KJV.

The other editions are later critical or Byzantine editions, included so the Greek text can be compared across the main printed traditions.

## Editions

| Edition | Year | Editor | Text type | Books | Chapters | Verses | License |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [Textus Receptus, Stephanus](stephanus-1550-textus-receptus/01-matthew/01.md) | 1550 | Robert Estienne (Stephanus) | Textus Receptus (Byzantine tradition) | 27 | 260 | 7,956 | CC0 1.0 Universal (public domain dedication) |
| [Textus Receptus, Scrivener](scrivener-1894-textus-receptus/01-matthew/01.md) | 1894 | F. H. A. Scrivener | Textus Receptus (Byzantine tradition; the Greek text underlying the KJV) | 27 | 260 | 7,957 | Data files provided free of charge without any limitation on use (per the source README); the accompanying software is GPL-3.0 |
| [Westcott-Hort](westcott-hort-1881/01-matthew/01.md) | 1881 | B. F. Westcott and F. J. A. Hort | Critical text (Alexandrian / "Neutral") | 27 | 260 | 7,941 | CC BY-SA 3.0 US |
| [Tischendorf 8th edition](tischendorf-8th-1869-1872/01-matthew/01.md) | 1869–1872 | Constantin von Tischendorf | Critical text | 27 | 260 | 7,939 | Public Domain |
| [Nestle 1904](nestle-1904/01-matthew/01.md) | 1904 | Eberhard Nestle | Critical text (early Nestle edition) | 27 | 260 | 7,943 | Public domain (base text, per the source README); morphology CC0 1.0 |
| [Antoniades Patriarchal 1904](antoniades-1904-patriarchal/01-matthew/01.md) | 1904 | Vasileios Antoniades (for the Ecumenical Patriarchate of Constantinople) | Byzantine (Greek Orthodox ecclesiastical text) | 27 | 260 | 7,958 | Public Domain |
| [Robinson-Pierpont Byzantine Textform](robinson-pierpont-byzantine/01-matthew/01.md) | 2018 (2023 adjustments) | Maurice A. Robinson and William G. Pierpont | Byzantine majority text | 27 | 260 | 7,953 | Public Domain / CC0 1.0 |
| [SBL Greek New Testament](sblgnt-2010/01-matthew/01.md) | 2010 | Michael W. Holmes | Critical text | 27 | 260 | 7,927 | CC BY 4.0 |

Verse counts differ because editions differ in which verses they print. In this set, the two Textus Receptus editions and the Antoniades Patriarchal text include verses that the critical editions generally omit, such as Matthew 17:21, Mark 9:44, Luke 23:17, and Acts 8:37. There are exceptions: Robinson-Pierpont includes many of these verses but not Acts 8:37, Acts 15:34, or Luke 17:36; Westcott-Hort prints Matthew 23:14; Nestle 1904 prints John 5:4; and the SBLGNT prints Romans 16:24. The SBLGNT text here does not include John 7:53–8:11 (the SBLGNT repository reverted its 2023 addition of that passage); the other seven editions include it. Nestle 1904 also prints the shorter ending of Mark, which is placed after Mark 16:8 and labeled "Shorter ending". Stephanus 1550 lacks Luke 17:36, which Scrivener 1894 includes.

## Layout

```
greek-nt/
  README.md
  PROVENANCE.md
  <edition>/NN-book/CC.md
```

Each chapter file begins with front matter giving the edition, year, editor, book, chapter, source, source URL, license, attribution, and the changes made.

## Not included

- **Nestle-Aland 28th edition (NA28) and UBS 5th edition (UBS5):** copyrighted modern critical editions.
- **Tregelles Greek New Testament:** the available transcription (Tyndale House, via mrgreekgeek/tregelles-greek-nt) is licensed CC BY-NC-SA 3.0, which is non-commercial.
- **CrossWire SWORD modules** of the TR, Byzantine, Antoniades, Elzevir, and Westcott-Hort texts: marked CC BY-NC-SA 4.0 (the CrossWire SBLGNT module is marked non-commercial). The same texts were taken from openly licensed sources instead.
- **Elzevir 1624 Textus Receptus:** the byztxt transcription is public domain but unaccented Beta Code, and the accented CrossWire module is non-commercial. Left out because two accented Textus Receptus editions are already included.
- **eBible.org grctr:** public domain, but it is a 2022 collation of Stephanus 1550, Elzevir 1624, and Scrivener 1881, not one historical edition.
- **Center for New Testament Restoration texts** (Statistical Restoration, King James TR reconstruction, BHP; CC BY 4.0 / CC BY-SA 4.0): modern reconstructions rather than historical editions. Note that in the CNTR transcriptions, "SR" means Statistical Restoration, not Scrivener.
- **Solid Rock Greek New Testament** (public domain): a modern Byzantine-priority compilation.
- **STEPBible TAGNT and OpenGNT:** amalgamated tagged texts that mix readings of several editions, including NA28.
