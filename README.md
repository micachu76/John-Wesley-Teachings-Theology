# John Wesley Teachings & Theology

All things John Wesley for teaching.

This repository is a public-domain study library of historic Wesleyan theology. The Wesley corpus is Wesley’s own writing or a classic pre-1931 orthodox Wesleyan work, taken from a verifiable public-domain edition. Wave 4 adds the complete Berean Standard Bible, dedicated to the public domain on April 30, 2023. Modern copyrighted editions, modern footnotes, and copyrighted Bible translations are not included.

## Master guide

| Section | Contents | Index |
| --- | --- | --- |
| Sermons | 141 sermons from the 1872 Jackson edition, plus Wesley’s Preface | [index/SERMON_INDEX.md](index/SERMON_INDEX.md) |
| New Testament Notes | Preface, 27 book introductions, and 260 chapter files | [nt-notes/INDEX.md](nt-notes/INDEX.md) |
| Old Testament Notes | Preface, 39 book introductions, and 929 chapter files | [ot-notes/INDEX.md](ot-notes/INDEX.md) |
| Treatises | Nine core doctrinal and practical works | [treatises/INDEX.md](treatises/INDEX.md) |
| Hymns | 1780 *Collection of Hymns*, Preface and hymns 1–525 | [hymns/INDEX.md](hymns/INDEX.md) |
| Journal | Jackson 1872 Journal, Numbers I–XXI | [journal/INDEX.md](journal/INDEX.md) |
| Letters | Jackson 1872 Letters, nos. 1–923 | [letters/INDEX.md](letters/INDEX.md) |
| Heritage | Fletcher, Watson, and Pope | [heritage/INDEX.md](heritage/INDEX.md) |
| Berean Standard Bible | Complete public-domain BSB: 66 books, 1,189 chapters, 31,102 verses | [bible/bsb/INDEX.md](bible/bsb/INDEX.md) |
| Dead Sea Scrolls | 1,129 Hebrew and Aramaic transcriptions from Qumran-Digital, CC BY-SA 4.0 (not Wesley’s writings) | [dead-sea-scrolls/README.md](dead-sea-scrolls/README.md) |
| Greek New Testament | Eight Greek editions, including the Textus Receptus (Stephanus 1550 and Scrivener 1894), the Greek tradition behind the KJV and Wesley’s 1755 New Testament Notes | [greek-nt/README.md](greek-nt/README.md) |
| Provenance | Copyright and public-domain ledger for Waves 1–5 | [PROVENANCE.md](PROVENANCE.md) |

Also useful:

- [Scripture index](index/SCRIPTURE_INDEX.md)
- [Themes index](index/THEMES_INDEX.md)
- [Sermon catalog (JSON)](index/sermon-catalog.json)
- [Library guide](LIBRARY_GUIDE.md)

## How to study from this library

1. Start with Wesley’s [sermon Preface](sermons/000-preface.md) and the Standard Sermons 1–44 in the [sermon index](index/SERMON_INDEX.md).
2. Read the [hymn Preface](hymns/00-preface.md). Wesley calls the 1780 Collection “a little body of experimental and practical divinity.”
3. Follow the [Journal index](journal/INDEX.md) for Oxford, Georgia, Aldersgate on May 24, 1738, and Bristol field preaching.
4. Use the [Notes on the Old Testament](ot-notes/INDEX.md) and the [Notes on the New Testament](nt-notes/INDEX.md) beside the sermons and hymns, with the [Berean Standard Bible](bible/bsb/INDEX.md) as the Scripture text.
5. Read the [treatises](treatises/INDEX.md) for Methodist identity, discipline, and Christian perfection.
6. Use the [letters](letters/INDEX.md) for pastoral theology, and [heritage](heritage/INDEX.md) for Fletcher, Watson, and Pope.

## Folder layout

```
sermons/       Jackson sermons 001–141 and the Preface
nt-notes/      Explanatory Notes Upon the New Testament
ot-notes/      Explanatory Notes Upon the Old Testament
treatises/     Core doctrinal and practical treatises
hymns/         1780 Collection arranged by Wesley’s parts and sections
journal/       Journal extracts from Jackson’s 1872 edition
letters/       Letters from Jackson’s 1872 edition
heritage/      Classic pre-1931 Wesleyan theological commentary
bible/bsb/     Complete public-domain Berean Standard Bible
dead-sea-scrolls/  Dead Sea Scrolls transcriptions, CC BY-SA 4.0
greek-nt/      Eight Greek New Testament editions, public domain or openly licensed
index/         Sermon catalog and scripture/theme indexes
scripts/       Build and verification scripts
```

## Public-domain attribution

The Wesley works are in the public domain in the United States. Electronic sources include CCEL, Project Gutenberg, and pre-1931 print editions digitized for study. The Berean Standard Bible is dedicated to the public domain by Berean Bible as of April 30, 2023. See [PROVENANCE.md](PROVENANCE.md) for the work-by-work ledger: author, original year, edition year, source URL, and public-domain basis.

Later scholarly collections, such as the Bicentennial edition of Wesley’s works, are not included. Copyrighted Bible translations are not included.

The Dead Sea Scrolls folder is an exception to the public-domain rule only in license type: those transcriptions are openly licensed under CC BY-SA 4.0, which allows redistribution with attribution and share-alike. They are ancient manuscripts, not Wesley texts. See [dead-sea-scrolls/PROVENANCE.md](dead-sea-scrolls/PROVENANCE.md).

The Greek New Testament folder holds eight Greek editions that are public domain or openly licensed (CC0, CC BY 4.0, CC BY-SA 3.0). They are Scripture texts, not Wesley texts. See [greek-nt/PROVENANCE.md](greek-nt/PROVENANCE.md).

## Verification

```bash
python3 scripts/verify_corpus.py
python3 scripts/verify_library_wave2.py
python3 scripts/verify_library_wave3.py
python3 scripts/verify_bsb.py
```
