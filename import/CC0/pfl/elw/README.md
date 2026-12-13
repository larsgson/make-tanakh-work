# Es lewennische Wort (ELW): West Palatine-South Saarland Bible

Translated by Dieter Zimmer; released under CC0 1.0 (his permission to the user, 2026-11-16). Language: Palatine
German (`pfl`), the West Palatine-South Saarland dialect (Rhine Franconian).

- `source/`: his USFM files, Hosea-Malachi and the NT (+ introduction `A7INT`, glossary `A9GLO`). They are the text.
- `text/`: the repo's chapter files, rebuilt by `python3 import/CC0/pfl/elw/build_text.py` (git-ignored).
- Genesis-Daniel exist only as early Word drafts; at the translator's wish they are not used. They and his
  dictionary (`Wörterbuch.xlsx`) are kept outside git in `download/reference-pfl/elw-early-drafts/`.

Used as the style corpus of `export/pfl/pfl_BSB`, whose first Tanakh drafts are the readings of the film
*The Covenant* (`import/stories/the-covenant/`).
