"""The checks of one chapter inside the drafting loop (docs/workflow.md, the book agent): one command, one list.
The drafting agent runs it after each chapter and fixes what it finds before the next one.

To fix (the command fails while any is left):
  - format and verses: scripts/check_draft.py (--spell where the project's mode sets the spell check)
  - alignment (a .align beside the draft, OT and NT): scripts/full_align.py check
  - quotations in the chapter's notes and footnotes: scripts/quotes.py
  - the language store (export/<project>/profile/): scripts/language_profile.py check --project, as check_project.py runs
    it (an unknown method, a value no cited verse has, ...); run again only when the store, the drafts or the editions
    changed since it last passed
  - verb marking, in a binding project (`pack_grammar`, scripts/modes.py: by default for an unknown language with
    clearly marked cells): a verb of a cell the human OT clearly marks whose tagged words lack the pattern, unless the
    notes say why (`unmarked <ch>:<v> ...`), scripts/cell_check.py (binding_fix)
To review (reported, not failed; questions, not errors: a flagged word the agent knows to be right stays, with a
one-line note in the chapter's notes; never changed to quiet a check):
  - spelling (check_draft.py --spell): forms the corpus writes with other marks, store forms it writes in a one-rule
    variant of the same word (the forms it doesn't have: a count, INFO)
  - lost or added negations: scripts/rough_check.py (its markers are learned from the corpus; with a .align beside the
    draft, a negation the alignment links to a draft word counts too, so a negation word that is also a common other
    word, Hebrew אל "do not" / "to", is no false flag)
  - verb marking (a store with observed verb cells and an OT in the style corpus): a cell the book's drafts mark
    clearly less often than the human OT does, scripts/cell_check.py (book_review)
  - word parts (a store with affix chains that mark Greek features, and the NT aligned to the Greek): a Hebrew verb whose
    draft word lacks the affix for its subject, object, negation or mood, where the human NT carries it on most verbs
    with that feature, scripts/morphs.py (chain_review; `morphs.py <project> rates` shows which are checked)
  - a Hebrew target (language he): the copy check, scripts/heb_copy.py
  - alternations (store entries with an `alternation` block): a draft word written with marks whose cues in the NT
    (the word before or after, the Greek lemma; in the OT the LXX word of the Hebrew it renders) point only to another
    form, scripts/alternations.py (review)
  - names against the book so far (from the .align files, OT and NT): a name of the original rendered in this chapter
    otherwise than in the earlier chapters of the book (their most frequent rendering, seen at least twice)
  - words (a project with export/<project>/_learn/words.db, scripts/words.py build; docs/word-db.md): a decided store
    term whose source word is in the verse and whose value isn't; a draft form the corpus never writes while it writes
    a one-rule variant (doubled consonant, y/i, ä/e, long vowel, diphthong), store forms included, unless the word
    DB's links show the variant to render another source word (without evidence: a question); other marks only;
    a form in the corpus's spelling where the project respells it (`orthography.respell`); a content word whose usual
    corpus form isn't in the verse. The chapter itself is left out of the counts. INFO: found/checkable

Usage: python3 scripts/chapter_check.py <project> <code> <chapter>
"""
import collections, contextlib, difflib, io, os, re, runpy, sqlite3, sys

KEEP_RULE = ("REVIEW lines are questions, not errors: a flagged word you know to be right stays as it is, with a "
             "one-line note in the chapter's notes (the word, why it is right); never change a right word to quiet a check")

CODE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.environ.get("MAKE_TANAKH_ROOT") or CODE)   # the data root (books.py)
sys.path.insert(0, os.path.join(CODE, "scripts"))
from books import BY_CODE, tools  # noqa: E402
from project import project, project_dir  # noqa: E402
import modes  # noqa: E402


def run(*args):
    """a check script, run in this process as from the command line (in ROOT): (exit code, its output). One process for
    every check: the corpus is tokenised once (langtools keeps the results), and nothing is started four times over"""
    path, *rest = tools(args)
    out, old, cwd, code = io.StringIO(), sys.argv, os.getcwd(), 0
    sys.argv = [path, *rest]
    try:
        os.chdir(ROOT)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            runpy.run_path(path, run_name="__main__")
    except SystemExit as x:
        if isinstance(x.code, str):
            out.write(x.code + "\n"); code = 1
        else:
            code = x.code or 0
    except Exception as x:                       # noqa: BLE001  (a check that breaks is reported, as a subprocess's would be)
        out.write(f"{type(x).__name__}: {x}\n"); code = 1
    finally:
        sys.argv = old
        os.chdir(cwd)
    return code, out.getvalue().strip()


def names(pname, code, upto):
    """{lexeme: {chapter: Counter(rendering)}} of the original's proper names, from the .align files of chapters <= upto"""
    import full_align as FA
    if BY_CODE[code][2] == "nt":
        con = sqlite3.connect(os.path.join(ROOT, "orig", "grc.sqlite"))
        proper = {k: lx for k, lx in con.execute("select key, lemma from tokens where book = ? and type = 'proper'",
                                                 (code.upper(),))}
    else:
        con = sqlite3.connect(os.path.join(ROOT, "orig", "heb.sqlite"))
        proper = {k: lx for k, lx in con.execute("select key, lexeme from tokens where book = ? and type = 'proper'",
                                                 (code.upper(),))}
    out = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for c, ch, txt, al in FA.chapters(pname, code):
        if ch > upto or not os.path.exists(al):
            continue
        _, rows = FA.read_chapter(al)
        verses = dict(FA.draft_texts(txt))
        for v, (main, _, _) in rows.items():
            words = FA.tokenize(verses.get(v, ""))
            keys = FA.index(code.upper(), "keys").get(f"{code.upper()} {ch}:{v}", [])
            for o, pos in FA.parse(main).items():
                for k in (keys[o].split("+") if o < len(keys) and keys[o] else []):
                    if proper.get(k) and pos:
                        out[proper[k]][ch][" ".join(words[i] for i in pos if i < len(words))] += 1
    return out


def same_name(a, b):
    """the same name with other prefixes or suffixes of the language (בבית לחם / מבית לחם, ליהודה / שביהודה)"""
    m = difflib.SequenceMatcher(None, a, b, autojunk=False).find_longest_match(0, len(a), 0, len(b)).size
    short = min(len(a), len(b))
    if short < 3:                       # a two-letter name (נח, שם): the whole of it, with at most two letters added
        return m == short and abs(len(a) - len(b)) <= 2
    return m >= 3 and m >= short - 3


def name_flags(pname, code, ch):
    flags = []
    for lx, by_ch in names(pname, code, ch).items():
        if ch not in by_ch:
            continue
        before = collections.Counter()
        for c, n in by_ch.items():
            if c < ch:
                before.update(n)
        if not before:
            continue
        top, k = before.most_common(1)[0]
        if k < 2:
            continue
        for form in by_ch[ch]:
            if not same_name(form, top):
                flags.append(f"name {lx}: “{form}” here, “{top}” in the earlier chapters ({k}x)")
    return flags


def store_check(pname):
    """the store validator's problems, ["store: …"]; [] when it passes, or passed on the same store, drafts and editions"""
    import glob, hashlib, json
    from langtools import Project
    prof = os.path.join(project_dir(pname), "profile")
    if not glob.glob(os.path.join(prof, "*.json")) and not os.path.isdir(os.path.join(prof, "register")):
        return []
    h = hashlib.sha256(open(os.path.join(CODE, "scripts", "language_profile.py"), "rb").read())
    for dp, _, fs in sorted(os.walk(prof)):
        for f in sorted(fs):
            h.update(f.encode()); h.update(open(os.path.join(dp, f), "rb").read())
    for d in Project(pname).text_dirs() + sorted(glob.glob(os.path.join(project_dir(pname), "[0-9a-z]" * 3))):
        for f in sorted(glob.glob(os.path.join(d, "*.txt"))):   # evidence cites the editions' verses and the drafts'
            st = os.stat(f); h.update(f"{f} {st.st_size} {st.st_mtime_ns}".encode())
    memo = os.path.join(project_dir(pname), "_learn", "cache", "store_check.json")
    try:
        if json.load(open(memo, encoding="utf-8")).get("passed") == h.hexdigest():
            return []
    except (OSError, ValueError):
        pass
    rc, out = run("scripts/language_profile.py", "check", prof, "--project", pname)
    if rc:
        bad = [l.strip()[len("problem: "):] for l in out.splitlines() if l.strip().startswith("problem:")] or out.splitlines()[:1]
        return [f"store: {l}" for l in bad[:15]] + ([f"store: {len(bad) - 15} more (python3 scripts/language_profile.py "
                                                     f"check {os.path.relpath(prof, ROOT)} --project {pname})"] if len(bad) > 15 else [])
    os.makedirs(os.path.dirname(memo), exist_ok=True)
    tmp = f"{memo}.{os.getpid()}"
    json.dump({"passed": h.hexdigest()}, open(tmp, "w", encoding="utf-8"))
    os.replace(tmp, memo)
    return []


def main(a):
    if len(a) != 3:
        print(__doc__); sys.exit(2)
    pname, code, ch = a[0], a[1], int(a[2])
    p, m = project(pname), modes.mode(project(a[0]))
    d = os.path.join(project_dir(pname), code)
    nnn = f"{ch:03d}"
    txt = os.path.join(d, f"{code}{nnn}.txt")
    if not os.path.exists(txt):
        sys.exit(f"no {os.path.relpath(txt, ROOT)}")
    fix, review, info = [], [], []
    rc, out = run("scripts/check_draft.py", pname, code, "--chapter", str(ch), *(["--spell"] if m["spell_check"] else []))
    spell = re.compile(r"\S+: (spelling|built from parts|not in the corpus): ")   # questions, never to fix
    review += [f"check_draft: {l}" for l in out.splitlines() if re.match(r"\S+: spelling: ", l)]
    new = [l.split(": ", 2)[2] for l in out.splitlines() if re.match(r"\S+: not in the corpus: ", l)]
    if new:
        info.append(f"check_draft: {len(new[0].split(', '))} forms not in the corpus (new words, names, typos; "
                    f"check_draft.py --spell lists them)")
    if rc or not re.search(r"\b0 with problems", out):
        fix += [f"check_draft: {l}" for l in out.splitlines() if l.strip() and "chapters checked" not in l
                and not spell.match(l)]
    if os.path.exists(os.path.join(d, f"{code}{nnn}.align")):
        rc, out = run("scripts/full_align.py", "check", pname, code, str(ch))
        if rc or not out.rstrip().endswith("ok"):
            fix += [f"alignment: {l}" for l in out.splitlines() if l.strip()]
    side = [os.path.join(d, f"{code}{nnn}{s}") for s in ("_notes.md", "_footnotes.txt")]
    side = [f for f in side if os.path.exists(f)]
    if side:
        rc, out = run("scripts/quotes.py", pname, *side)
        if rc or not re.search(r"\b0 problems", out):
            fix += [f"quotations: {l}" for l in out.splitlines() if l.strip() and "CREDITS.md" not in l]
    fix += store_check(pname)
    rc, out = run("scripts/rough_check.py", pname, txt, "--no-added")
    review += [f"negation {l}" for l in out.splitlines() if re.match(r"\d+:\d+\s", l)]
    if (p.get("language") or "").split("-")[0] in ("he", "heb") and BY_CODE[code][2] == "ot":
        rc, out = run("scripts/heb_copy.py", pname, code, str(ch))
        review += [f"copy: {l}" for l in out.splitlines() if l.startswith(f"{code}{nnn}") and " 0 verses" not in l]
    review += name_flags(pname, code, ch)
    if BY_CODE[code][2] == "ot":
        import cell_check
        fix += cell_check.binding_fix(pname, code, ch)
        review += cell_check.book_review(pname, code, ch)
        import morphs                             # affix chains: the parts the Hebrew verb calls for (morphs.py review)
        if os.path.exists(os.path.join(d, f"{code}{nnn}.align")) or os.path.exists(os.path.join(d, f"{code}{nnn}.tagged")):
            review += morphs.chain_review(pname, code, ch)
    import alternations                           # forms told apart by their marks (tone): the store's cues
    review += alternations.review(pname, code, ch)
    import words                                  # the corpus's words (words.db): decided terms, spelling, expected forms
    if os.path.exists(words.db_file(pname)):
        f = {}
        review += words.review(pname, code, ch, figure=f)
        info.append(words.figure_line(f))
    print(f"{pname} {code} {ch}: {len(fix)} to fix, {len(review)} to review")
    for l in fix:
        print(f"  FIX     {l}")
    for l in review:
        print(f"  REVIEW  {l}")
    if review:
        print(f"  NOTE    {KEEP_RULE}")
    for l in info:
        print(f"  INFO    {l}")
    if not fix:                                   # the stamp: the decisions the chapter was checked with (lifecycle.py)
        try:
            import lifecycle
            lifecycle.stamp(pname, code, ch, "checked")
        except Exception as x:                    # noqa: BLE001  (a stamp never fails the check)
            print(f"  INFO    no stamp: {x}")
    sys.exit(1 if fix else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
