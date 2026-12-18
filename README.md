# make-tanakh-work

Bible drafts made with the [make-tanakh](https://github.com/bcv-commons/make-tanakh) toolkit: chapter by chapter,
**directly from the Hebrew and Greek**, with the **BSB** as the only assisting translation and existing translations
in the target language as **style** models. This repo is a **work copy** of the template: it holds the projects and
their data, and takes the tools (`scripts/`, `docs/`, `.claude/`, unchanged) by merging the template's tags.
How it stands among the related repos: [`RELATIONS.md`](RELATIONS.md).

The top entry of [`CHANGELOG.md`](CHANGELOG.md) is the template version this copy stands on. Every chapter is an
unreviewed **draft** until a language team publishes it (`STATUS.md` in each project).

**Why "Tanakh"?** It is the Jewish name for the Hebrew Bible: Torah, Nevi'im (Prophets) and Ketuvim (Writings). The
template's README [says more](https://github.com/bcv-commons/make-tanakh#why-tanakh).

## Projects

| Project | Language | Style models | Drafted |
|---|---|---|---|
| `export/dan/dan_BSB/` | Danish, continuing Den Frie Bibel (CC0) | Den Frie Bibel | 429 Tanakh chapters: with Den Frie Bibel the Tanakh is complete |
| `export/ch-de-be/ch-de-be_BSB/` | Bern German (Bärndütsch) | Bietenhard's Bern German NT (non-free, local only) | the whole Tanakh (929 chapters); Ephesians, John |
| `export/pfl/pfl_BSB/` | West Palatine | Dieter Zimmer's ELW (CC0 by permission) | the film readings and Open Bible Stories verses |
| `export/de-at-wien/de-at-wien_BSB/` | Viennese | Teuschl, Sedlaczek (non-free, local only) | Matthew, Psalms 1 and 23; the film readings and Open Bible Stories verses |
| `export/jam/jam_BSB/` | Jamaican Creole | Di Jamiekan Nyuu Testiment (non-free, local only) | the film readings and Open Bible Stories verses |

**Story runs.** For languages with an NT but no complete Tanakh we draft the Tanakh verses that two story sets
read: the film *The Covenant* (410 readings) and Open Bible Stories (585 more verses). Verses an edition of the
language already has are left out.

| State | Projects |
|---|---|
| Film and Open Bible Stories complete | acm aeb apd auh ava ayp bfy bgq bqi cwe de-at-wien de-kurpf de-opf dhd dik dty ffm frs fuf fuh fuq gbm glk jam nmq pfl ruf sbs sdh stq tap wmw yom ziw |
| Film readings done; Open Bible Stories queued | ahr bcc hae kbd kfy krj lez ljp luz mag mai max mey mfe mtr mup pga qxq rki rkt rmn sah sas sck sgj syl tcy thl tly vah xal xmm |
| Not drafted yet | adx, de-markgr, de-meckl, de-sieg |

Nine of the complete ones are Bantu languages: Aushi `auh`, Kwere `cwe`, Luguru `ruf`, Mwani `wmw`, Nambya `nmq`,
Subiya `sbs`, Taabwa `tap`, Yombe `yom` and Zigula `ziw`.

Languages the model doesn't know (Kuni `kvg`, Zinza `zin`, …) are bcv-commons/make-tanakh-grammar's, not ours; their
data stays here only until grammar has it.

Each project has its drafts (`<code>/<code>NNN.txt` with notes, footnotes and word alignment `.align`), its language
store (`profile/`), its wiki (`wiki/`), `STATUS.md` and `CREDITS.md`. The editions' texts are not in git; non-free
ones stay on the maintainer's machine, and work derived from them that may not be public goes to `local_output/`
(never in git).

## Publishing

Drafts are published only to **[global-tanakh](https://github.com/global-tanakh)**, one CC0 repo per language
(`scripts/publish_repo.py`, [`docs/publishing.md`](docs/publishing.md)). From this repo so far:

| Language | Repo |
|---|---|
| Danish | [global-tanakh/dan](https://github.com/global-tanakh/dan) |
| Bern German | [global-tanakh/gsw-be](https://github.com/global-tanakh/gsw-be) |
| West Palatine | [global-tanakh/pfl](https://github.com/global-tanakh/pfl) |
| Kurpfälzisch | [global-tanakh/pfl-kurpf](https://github.com/global-tanakh/pfl-kurpf) |
| Viennese | [global-tanakh/bar-wien](https://github.com/global-tanakh/bar-wien) |
| Oberpfälzisch | [global-tanakh/bar-opf](https://github.com/global-tanakh/bar-opf) |
| East Frisian Low Saxon | [global-tanakh/frs](https://github.com/global-tanakh/frs) |
| Saterland Frisian | [global-tanakh/stq](https://github.com/global-tanakh/stq) |
| Jamaican Creole | [global-tanakh/jam](https://github.com/global-tanakh/jam) |
| Aushi | [global-tanakh/auh](https://github.com/global-tanakh/auh) |
| Kwere | [global-tanakh/cwe](https://github.com/global-tanakh/cwe) |
| Luguru | [global-tanakh/ruf](https://github.com/global-tanakh/ruf) |
| Mwani | [global-tanakh/wmw](https://github.com/global-tanakh/wmw) |
| Nambya | [global-tanakh/nmq](https://github.com/global-tanakh/nmq) |
| Subiya | [global-tanakh/sbs](https://github.com/global-tanakh/sbs) |
| Taabwa | [global-tanakh/tap](https://github.com/global-tanakh/tap) |
| Yombe | [global-tanakh/yom](https://github.com/global-tanakh/yom) |
| Zigula | [global-tanakh/ziw](https://github.com/global-tanakh/ziw) |

**To read them:** [bibel.wiki](https://bibel.wiki), for example [Joshua 2 in West
Palatine](https://bibel.wiki/pfl-x-tanakh/b/jos/2).

**To correct them:** open an issue or a pull request in the language's global-tanakh repo, not here. Its
`CONTRIBUTING.md` says how.

The language analysis (store, wiki, notes) goes to the Hugging Face dataset `bcv-commons/language-analysis`
(`scripts/publish_hf.py`). Org, dataset and publisher are set in `publish.yaml`, each project's repo name and tag in
its `project.yaml` (`publish:`).

Of a project, only `project.yaml` and `style_guide.md` enter this repo's git (`.gitignore`). The drafts of `dan`,
`ch-de-be` and part of `jam` are still tracked from before; they leave git once published. The old website on the
`site` branch no longer receives drafts.

## Layout

```
reference/      the assisting translations                                             *
  BSB/          Berean Standard Bible, whole Bible           gen001.txt … rev022.txt
  MSB/          Majority Standard Bible, NT only             mat001.txt … rev022.txt
orig/                                                                                  *
  heb/          Hebrew/Aramaic Tanakh (Hebrew verse numbers) gen001.txt …
  grc/          Berean Greek Bible (BGB), the BSB's Greek    mat001.txt … (+ _notes.txt)
  grc-rp/       Robinson-Pierpont 2018, the MSB's Greek      mat001.txt … (+ _notes.txt)
  vrs/          Hebrew -> BSB verse numbering maps
import/         existing translations, by licence (CC0/, CC-BY/, CC-BY-SA/, CC-NC/, CC-ND/, non-free/)
  <language>/<edition>/   edition.yaml + text/ (the text is fetched, not kept in git)
export/         our drafts, public domain (CC0); only project.yaml and style_guide.md in git
  <language>/<lang>_BSB/  one project: project.yaml, status.yaml + STATUS.md, CREDITS.md
    <code>/     <code>NNN.txt, <code>NNN_notes.md, <code>NNN_footnotes.txt, style guide
    _eval/      test drafts and reports; _eval/local/ is not in git
local_output/   derived work that may not be public, for its rights holder (docs/licensing.md)  *
books.tsv       book codes, names, chapter counts
docs/           onboarding, workflow, configuration, sources, licensing, formats, related repos, prompt templates
scripts/        conversion, prompts, checks
.claude/skills/ Claude Code skills
download/       raw source files                                                       *
publish.yaml    where drafts and analysis are published (global-tanakh, HF)
```

`*` Not in git. `scripts/setup.py` downloads the sources at pinned versions and builds their folders;
`local_output/` appears only when a project needs it. The
`_notes.txt` files hold each Greek text's own notes (the BGB's footnotes; Robinson-Pierpont's differences from
Nestle-Aland). All files use the **BSB book codes** (`gen`, `1ki`, `jhn`, …) plus a three-digit chapter number.

Formats: the language store in [`docs/language-store.md`](docs/language-store.md), clause sidecars in
[`docs/clause-sidecar.md`](docs/clause-sidecar.md), configuration fields in
[`docs/configuration.md`](docs/configuration.md).

## Working on a project

Requirements: Python 3 with PyYAML and `usfmtc`; numpy and scipy for the style check (`scripts/style.py`); eflomal,
if installed, for better alignment lexicons (`scripts/align.py`; see `docs/onboarding.md`, *External tools*); pysword
for the second-draft model's Greek source (`import/CC0/ell/vamvas/`).

In [Claude Code](https://claude.com/claude-code), `CLAUDE.md` gives the rules and five skills guide the main tasks:
`import-edition`, `new-project`, `learn-language` (a language the model doesn't know), `draft-chapter` and
`audit-store` (checks a language store's affixes on the words they split).

1. **Sources** (about a minute): `python3 scripts/setup.py`. For the Tanakh add the Hebrew clause layouts:
   `--heb bhsa,bcv-query`. BHSA (the default drafting layout) needs `text-fabric` and is for non-commercial use only.
   For an open setup use `--heb bcv-query --drafting bcv-query`.
2. **Editions:** `python3 scripts/setup.py --only editions` fetches every edition with a `fetch:` recipe;
   `python3 scripts/fetch_edition.py <edition>` fetches one. `edition.yaml` says where any other text comes from.
3. **Check a project:** `python3 scripts/modes.py <project>` (its mode) and `python3 scripts/check_project.py
   <project>` (drafts, store, wiki, quotations, status).
4. **Draft a book:** `python3 scripts/make_prompt.py <project> <code> --book` prints the prompt for one book agent.
   It drafts the chapters one after another and checks each with `scripts/chapter_check.py`. The `draft-chapter`
   skill runs this.
5. **Publish:** `python3 scripts/publish_repo.py <project> --repo <clone>` is a dry run against the language's
   global-tanakh clone; `--apply` commits there, and you push. A new language's repo gets its first content with
   `--init --repo <new folder>` ([`docs/publishing.md`](docs/publishing.md)).

Once per clone, before your first commit: `git config core.hooksPath .githooks` (runs the double check).

**Stories:** `python3 scripts/stories.py build <story> --project <project>` puts together the verses a story reads, in
its order, from a project's drafts. `python3 scripts/setup.py --only stories` fetches the reading list of the Open
Bible Stories: [`docs/stories.md`](docs/stories.md).

## Licence

- **Code** (`scripts/`): MIT, see `LICENSE`.
- **Documentation and templates:** CC0, see `LICENSE-docs`.
- **Our drafts** (`export/`): public domain under CC0, like the BSB and MSB.
- **Imported editions** (`import/`): their own licences, by folder (`import/README.md`).
- **Source texts:** their own licences, below.

What we learn from an edition (wiki, store, lexicons, statistics) is ours, CC0, for every edition. Quotations from
it are short and credited, and its text stays local (`docs/licensing.md`). Every chapter is a draft until a team
publishes it (`scripts/status.py`).

## Sources

| Folder | Text | Licence |
|---|---|---|
| `reference/BSB/` | Berean Standard Bible (bsb2usfm v5.16) | public domain (CC0) |
| `reference/MSB/` | Majority Standard Bible, NT (bsb2usfm v5.16) | public domain (CC0) |
| `orig/grc/` | Berean Greek Bible | public domain (CC0) |
| `orig/grc-rp/` | Robinson-Pierpont Byzantine Textform 2018 | public domain |
| `orig/vrs/` | Hebrew → English verse map (bcv-commons/bibles, from STEPBible TVTMS) | CC BY 4.0 |
| `orig/heb-bhsa/` | ETCBC BHSA 2021 clause atoms | **CC BY-NC 4.0** |
| `orig/heb-bcv-query/` | bcv-query Hebrew clause layout v0.37 (MACULA Hebrew + UHB) | CC BY-SA 4.0 |
| `orig/heb/` | the drafting layout: a copy of one of the two (BHSA by default) | as its source |

BHSA is the drafting layout, consulted like a reference work; its files are never published. bcv-query is for
every published clause structure, and the drafting layout for commercial users. `--drafting LAYOUT` picks the copy
in `orig/heb/`; `scripts/relayout.py` moves a draft between layouts. Versions and rebuilding: `docs/sources.md`.
