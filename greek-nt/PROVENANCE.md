# Greek New Testament provenance

Added December 29, 2026. Only editions that are public domain or openly licensed for redistribution were added. Each source's LICENSE or README was read before use.

## Textus Receptus, Stephanus (`stephanus-1550-textus-receptus/`)

- Edition: Textus Receptus, Stephanus (Robert Estienne) 3rd edition (1550)
- Editor: Robert Estienne (Stephanus)
- Source: kerkovits/TextusReceptus, OSIS XML (Stephanus 1550 base text with Scrivener 1894 variants in notes)
- Source URL: https://github.com/kerkovits/TextusReceptus
- Source version: kerkovits/TextusReceptus commit 1ba3475 (2025-08-20)
- License: CC0 1.0 Universal (public domain dedication) (https://creativecommons.org/publicdomain/zero/1.0/)
- License basis: The repository LICENSE file is the CC0 1.0 Universal dedication.
- Attribution: Textus Receptus (Stephanus 1550), OSIS XML by kerkovits/TextusReceptus, released under CC0 1.0.
- Changes: Extracted the Stephanus 1550 base text from the OSIS XML. Scrivener alternate readings (notes), Strong's numbers, morphology, and the subscription notes at the ends of books were omitted. Paragraph marks omitted; punctuation kept.
- Contents: 27 books, 260 chapters, 7,956 verses.

## Textus Receptus, Scrivener (`scrivener-1894-textus-receptus/`)

- Edition: Textus Receptus, Scrivener edition (1894)
- Editor: F. H. A. Scrivener
- Source: honza/textus-receptus, accented Scrivener 1894 text (gnt.flat.json)
- Source URL: https://github.com/honza/textus-receptus
- Source version: honza/textus-receptus commit 2bac2da (2024-08-31)
- License: Data files provided free of charge without any limitation on use (per the source README); the accompanying software is GPL-3.0 (https://github.com/honza/textus-receptus)
- License basis: The README says: "All of the data files are provided free of charge without any limitation on use." It adds that the associated software is GPL-3.0. Only the data were used.
- Attribution: Scrivener 1894 Textus Receptus, machine-readable accented text from honza/textus-receptus.
- Changes: Took the greek_text field of each verse; Strong's numbers, morphology, transliteration, and glosses omitted.
- Contents: 27 books, 260 chapters, 7,957 verses.

## Westcott-Hort (`westcott-hort-1881/`)

- Edition: The New Testament in the Original Greek, Westcott and Hort (1881)
- Editor: B. F. Westcott and F. J. A. Hort
- Source: ScrollTag, "Westcott and Hort Greek New Testament with accents, punctuation, morphology and lemmas", Version 1.0, by Joshua Grauman (wh-utf8.txt)
- Source URL: http://scrolltag.com/westcott_and_hort
- Source version: downloaded from scrolltag.com (wh-utf8.txt)
- License: CC BY-SA 3.0 US (https://creativecommons.org/licenses/by-sa/3.0/us/)
- License basis: The ScrollTag page states that the text by Joshua Grauman is licensed CC BY-SA 3.0 US.
- Attribution: Westcott and Hort Greek New Testament with accents, punctuation, morphology and lemmas, Version 1.0, by Joshua Grauman (ScrollTag), licensed CC BY-SA 3.0 US. This adaptation is shared under the same license.
- Changes: Converted to Unicode NFC (the source uses decomposed combining accents). Square brackets (words Westcott and Hort judged doubtful) and angle brackets (their "Western non-interpolations" / alternative readings) are kept as printed. In five places the source marks a rough breathing on a capital letter with an asterisk (*Ωδε); these were changed to the rough-breathing mark (῾Ωδε). Share-alike: CC BY-SA 3.0.
- Contents: 27 books, 260 chapters, 7,941 verses.

## Tischendorf 8th edition (`tischendorf-8th-1869-1872/`)

- Edition: Novum Testamentum Graece, Tischendorf 8th major critical edition (editio octava critica maior) (1869–1872)
- Editor: Constantin von Tischendorf
- Source: morphgnt/tischendorf-data, word-per-line version 2.8, Unicode (Tischendorf text based on G. Clint Yale's transcription, edited by Ulrik Sandborg-Petersen)
- Source URL: https://github.com/morphgnt/tischendorf-data
- Source version: morphgnt/tischendorf-data commit 795f2f4 (2019-02-05)
- License: Public Domain
- License basis: The source README says: "The text and its analysis are in the Public Domain. Copy freely."
- Attribution: Tischendorf's 8th edition Greek New Testament, based on G. Clint Yale's Tischendorf text, edited by Ulrik Sandborg-Petersen; public domain.
- Changes: Joined the word column of each verse; morphology, Strong's numbers, and lemmas omitted. Square brackets marking doubtful words kept.
- Contents: 27 books, 260 chapters, 7,939 verses.

## Nestle 1904 (`nestle-1904/`)

- Edition: Novum Testamentum Graece, Nestle 1904 (1904)
- Editor: Eberhard Nestle
- Source: biblicalhumanities/Nestle1904, morphology edition (morph/Nestle1904.csv); base text by Diego Renato dos Santos, morphology by Ulrik Sandborg-Petersen
- Source URL: https://github.com/biblicalhumanities/Nestle1904
- Source version: biblicalhumanities/Nestle1904 commit 713f28a (2023-05-11)
- License: Public domain (base text, per the source README); morphology CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- License basis: The xhtml README says the base text site "declares that its content is public domain"; the morphology README dedicates the morphology under CC0.
- Attribution: Nestle 1904 Greek New Testament, base text by Diego Renato dos Santos (public domain), via biblicalhumanities.org.
- Changes: Joined the text column of each verse, keeping attached punctuation; morphology, Strong's numbers, and lemmas omitted. Double brackets kept. The shorter ending of Mark, labeled Mark 16:99 in the source, is printed after Mark 16:8 as "Shorter ending".
- Contents: 27 books, 260 chapters, 7,943 verses.

## Antoniades Patriarchal 1904 (`antoniades-1904-patriarchal/`)

- Edition: Η Καινή Διαθήκη, Patriarchal edition of 1904 (Antoniades), with later corrections (1904)
- Editor: Vasileios Antoniades (for the Ecumenical Patriarchate of Constantinople)
- Source: eBible.org grcbyz, "1904 Patriarchal Greek New Testament with corrections from later editions" (USFM)
- Source URL: https://ebible.org/grcbyz/
- Source version: eBible.org USFM download, source files dated 25 Dec 2026
- License: Public Domain (https://ebible.org/grcbyz/copyright.htm)
- License basis: The eBible.org copyright page for grcbyz says "Public Domain".
- Attribution: 1904 Patriarchal Greek New Testament, eBible.org (grcbyz), Public Domain.
- Changes: Removed USFM markup, Strong's numbers, and footnotes; soft hyphens removed. Square brackets kept.
- Contents: 27 books, 260 chapters, 7,958 verses.

## Robinson-Pierpont Byzantine Textform (`robinson-pierpont-byzantine/`)

- Edition: The New Testament in the Original Greek: Byzantine Textform, Robinson-Pierpont (2018 edition with 2023 adjustments) (2018 (2023 adjustments))
- Editor: Maurice A. Robinson and William G. Pierpont
- Source: byztxt/byzantine-majority-text, editions/rp2018-2023, csv/accented/no-variants
- Source URL: https://github.com/byztxt/byzantine-majority-text
- Source version: byztxt/byzantine-majority-text commit ec71074 (2026-11-26)
- License: Public Domain / CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- License basis: The repository LICENSE says the repository, including textual contents, is in the public domain, and includes the CC0 1.0 dedication.
- Attribution: Robinson-Pierpont Byzantine Textform, byztxt/byzantine-majority-text, public domain (CC0).
- Changes: Used the accented text without variant brackets. Paragraph marks (¶) removed. Verse numbers printed in the source with no text (verses absent from this text) are omitted. The separate PA.csv (an alternate form of John 7:53–8:11) and ACT24.csv (a longer form of Acts 24:6–8) were not used; the main text of John already contains John 7:53–8:11.
- Contents: 27 books, 260 chapters, 7,953 verses.

## SBL Greek New Testament (`sblgnt-2010/`)

- Edition: The Greek New Testament: SBL Edition (SBLGNT) (2010)
- Editor: Michael W. Holmes
- Source: LogosBible/SBLGNT, plain-text files
- Source URL: https://github.com/LogosBible/SBLGNT
- Source version: LogosBible/SBLGNT commit 489e959 (2026-12-15)
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- License basis: The repository LICENSE and README license the SBLGNT under CC BY 4.0 (copyright 2010 Society of Biblical Literature and Logos Bible Software).
- Attribution: SBL Greek New Testament (SBLGNT), Copyright 2010 Society of Biblical Literature and Logos Bible Software, licensed CC BY 4.0.
- Changes: Removed the textual-variation markers ⸀ ⸁ ⸂ ⸃ ⸄ ⸅ and the index digits (1, 2) that follow a marker where the same marker occurs more than once in a verse. This text does not contain John 7:53–8:11.
- Contents: 27 books, 260 chapters, 7,927 verses.

## Checks

For every edition: 27 book folders, 260 chapter files, no empty files, valid UTF-8, Unicode NFC, and no leftover markup, Strong's numbers, or Latin letters in the verse text. Verse counts fall between 7,927 and 7,958.

Edition labels for the two Textus Receptus texts rest on the source descriptions: the kerkovits OSIS XML marks its base text against Scrivener readings given in notes, and the honza README describes its data as the 1894 Scrivener edition. A planned comparison against the byztxt Beta Code transcriptions was stopped before it finished, so it is not relied on here.

Spot check: Acts 8:37 is present in Stephanus 1550, Scrivener 1894, and Antoniades 1904, and absent in Westcott-Hort, Tischendorf, Nestle 1904, Robinson-Pierpont, and SBLGNT.

## Not included

See the "Not included" list in [README.md](README.md).
