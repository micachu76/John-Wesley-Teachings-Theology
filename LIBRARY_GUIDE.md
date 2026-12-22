# Library Guide: Wave 2

This guide covers the Wave 2 archive: Wesley's *Explanatory Notes Upon the New Testament* and a set of core theological treatises. All texts are public-domain. See [PROVENANCE.md](PROVENANCE.md) for sources and copyright basis.

## Layout

- [`nt-notes/`](nt-notes/INDEX.md) — Preface, 27 book introductions, and 260 chapter files.
- [`treatises/`](treatises/INDEX.md) — Nine foundational doctrinal and practical works.
- [`scripts/verify_library_wave2.py`](scripts/verify_library_wave2.py) — Automated completeness and cleanliness checks.
- [`scripts/build_library_wave2.py`](scripts/build_library_wave2.py) — Rebuilds the Markdown files from the public-domain sources.

Wave 2 does not modify `README.md`, `sermons/`, or `index/SERMON_INDEX.md`.

## New Testament chapter lookup

1. Open [nt-notes/INDEX.md](nt-notes/INDEX.md).
2. Choose a book. Each book folder is numbered in canonical order, from `01-matthew` through `27-revelation`.
3. Read `00-introduction.md` for Wesley's outline of the book.
4. Open the chapter file. Chapters are zero-padded: Matthew 1 is `nt-notes/01-matthew/01.md`; Revelation 22 is `nt-notes/27-revelation/22.md`.
5. Each chapter file begins with a metadata header: Book, Chapter, Edition, and Source URL.

Wesley's notes comment on successive phrases of the text. Verse numbers appear in bold, followed by the lemma and the note.

Start with the [Preface](nt-notes/00-preface.md). Wesley explains that he wrote chiefly for plain readers and that the notes are short on purpose.

## Theological study with the treatises

Use [treatises/INDEX.md](treatises/INDEX.md) for titles, years, and short summaries.

Suggested reading paths:

- **Methodist identity:** [The Character of a Methodist](treatises/the-character-of-a-methodist.md), [The Principles of a Methodist](treatises/the-principles-of-a-methodist.md), [Advice to the People Called Methodists](treatises/advice-to-the-people-called-methodists.md).
- **Discipline and doctrine:** [General Rules](treatises/general-rules-of-the-united-societies.md), [Articles of Religion](treatises/articles-of-religion-1784.md).
- **Salvation and holiness:** [An Earnest Appeal](treatises/an-earnest-appeal-to-men-of-reason-and-religion.md), [A Plain Account of Christian Perfection](treatises/a-plain-account-of-christian-perfection.md).
- **Public theology:** [A Letter to a Roman Catholic](treatises/a-letter-to-a-roman-catholic.md), [Thoughts Upon Slavery](treatises/thoughts-upon-slavery.md).

Read a treatise straight through, then return to the *Notes* on the scriptures Wesley cites. Romans, Galatians, and 1 John are especially useful companions to the perfection and justification treatises.

## Verification

```bash
python3 scripts/verify_library_wave2.py
```

The script confirms the Preface, 27 books, 260 chapter files, all treatise files, UTF-8 encoding, absence of leftover HTML/XML tags, non-empty content, and resolving internal Markdown links.
