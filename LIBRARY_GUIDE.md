# Library Guide

This guide covers the public-domain John Wesley library. See [README.md](README.md) for the master map and [PROVENANCE.md](PROVENANCE.md) for sources and copyright basis.

## Layout

- [`sermons/`](index/SERMON_INDEX.md) — 141 Jackson sermons and Wesley’s Preface.
- [`nt-notes/`](nt-notes/INDEX.md) — Preface, 27 book introductions, and 260 chapter files.
- [`ot-notes/`](ot-notes/INDEX.md) — Preface, 39 book introductions, and 929 chapter files.
- [`treatises/`](treatises/INDEX.md) — Nine foundational doctrinal and practical works.
- [`hymns/`](hymns/INDEX.md) — The 1780 Collection, Preface and hymns 1–525.
- [`journal/`](journal/INDEX.md) — Jackson’s 1872 Journal, Numbers I–XXI.
- [`letters/`](letters/INDEX.md) — Jackson’s 1872 Letters, nos. 1–923.
- [`heritage/`](heritage/INDEX.md) — Fletcher’s Checks, Watson’s Institutes, and Pope’s Compendium.
- [`bible/bsb/`](bible/bsb/INDEX.md) — Complete public-domain Berean Standard Bible, 66 books.
- [`dead-sea-scrolls/`](dead-sea-scrolls/README.md) — 1,129 Dead Sea Scrolls and related Judean Desert transcriptions in Hebrew and Aramaic, from Qumran-Digital under CC BY-SA 4.0.
- [`greek-nt/`](greek-nt/README.md) — Eight Greek New Testament editions in the original Greek: Textus Receptus (Stephanus 1550 and Scrivener 1894), Westcott-Hort 1881, Tischendorf 8th, Nestle 1904, Antoniades 1904, Robinson-Pierpont, and SBLGNT.

## Suggested paths

- **Doctrine:** Standard Sermons, then Watson’s *Institutes* and Pope’s *Compendium*.
- **Experience:** Hymn Preface, hymns on repentance and full redemption, and the Journal around May 24, 1738.
- **Controversy:** Fletcher’s *Checks*, with Wesley’s letters to Whitefield and Charles Wesley.
- **Pastoral care:** The Letters index, especially the letters to women correspondents and to the American preachers.
- **Scripture:** Read the [Berean Standard Bible](bible/bsb/INDEX.md) beside Wesley’s Notes, sermons, and the Scripture index.

## Verification

```bash
python3 scripts/verify_corpus.py
python3 scripts/verify_library_wave2.py
python3 scripts/verify_library_wave3.py
python3 scripts/verify_bsb.py
```
