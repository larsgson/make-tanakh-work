#!/usr/bin/env python3
"""publish_repo.py and publish_hf.py without project data: the verbatim screen (FORMAT.md 13), partial chapters, notes
and their anchors, the clause cut, the publisher list, the HF allow-list. Run: python3 scripts/tests/test_publish.py"""
import os, sys, tempfile, json, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import publish_repo as PR  # noqa: E402
import publish_hf as HF  # noqa: E402


def test_screen():
    team = "und Gott het gseit es söll Liecht wärde und es isch Liecht worde am erschte Tag"
    assert PR.fails("Gott het gseit, es söll Liecht wärde, und es isch Liecht worde", team)["run"] == 12   # a run of 10+
    assert PR.fails("Da het Gott gredt: Liecht söll sy!", team) is None
    # a unit of more than 10 words, 80% inside runs of 5 (no single run of 10)
    f = PR.fails("Gott het gseit es söll X und es isch Liecht worde", "Gott het gseit es söll A und es isch Liecht worde B")
    assert f == {"run": 5, "share": 0.909}, f
    assert PR.fails("Gott het gseit es söll X Y und es isch Liecht worde Z", "Gott het gseit es söll A B und es isch Liecht worde C") is None
    assert PR.norm("Gott-Vater, „Läbe“!") == ["gott", "vater", "läbe"]
    assert PR.norm("nø̀qa᷄v") == PR.norm("nø̀qa᷄v") and PR.norm("nø̀qa᷄v") != PR.norm("nøqav")   # tone kept


def test_ranges_and_notes():
    assert PR.ranges([1, 2, 3, 26]) == "1-3, 26" and PR.ranges([4]) == "4"
    toks = ["Und", "Noomi", "het", "gseit"]
    assert PR.anchor_of("Noomi: heisst di Liebi", toks) == 2 and PR.anchor_of("Allgemein", toks) == 4
    assert PR.inline_notes("v3 Er isch cho {T: Ordret: gange} und het gseh.") == [("T", 3, "Ordret: gange")]
    fm = PR.front_matter("RUT", 1, {"maturity": "Entwurf"}, ["a", "b", "c", "d", "e"], "1-3, 26")
    assert 'partial: "1-3, 26"' in fm.splitlines()[3] and PR.repo_status(fm)["maturity"] == "Entwurf"


def test_cut():
    # two clauses, tokens 0-2 linked to the first, 3-4 to the second; a third without words is `=`
    line = PR.units_line([("k1-k1", {"w1"}), ("k2-k2", {"w2"}), ("k3-k3", {"w3"})], 5, {"w1": [0, 2], "w2": [3, 4]})
    assert line == "k1-k1:0-2 k2-k2:3-4 k3-k3:=", line
    assert PR.units_line([], 3, {}) == ""


def test_publisher_list():
    d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, ".tanakh"))
    open(os.path.join(d, ".tanakh", "publisher.json"), "w").write(json.dumps({"login": "me", "publisher": "x", "named": "2026-11-17"}))
    cfg = {"publisher": {"login": "me", "name": "work", "url": "https://example.org/w"}, "hf_dataset": "o/la", "block": {"repo": "gsw-be"}}
    assert PR.publisher_json(d, cfg) == {"publishers": [{"login": "me", "name": "work", "url": "https://example.org/w",
                                                         "analysis": "hf://datasets/o/la/gsw-be"}]}
    open(os.path.join(d, ".tanakh", "publisher.json"), "w").write(json.dumps({"publishers": [{"login": "other"}, {"login": "me"}]}))
    assert [p["login"] for p in PR.publisher_json(d, cfg)["publishers"]] == ["other", "me"]   # its place kept
    open(os.path.join(d, ".tanakh", "language.json"), "w").write(json.dumps({"code": "gsw", "name": "Bernese German", "bcp47": "gsw"}))
    assert PR.language_json(d, dict(cfg, code="gsw", block={"repo": "gsw-be", "variety": "be"})) == {
        "code": "gsw", "variety": "be", "name": "Bernese German", "bcp47": "gsw"}             # the repository's tag is kept
    open(os.path.join(d, ".tanakh", "language.json"), "w").write(json.dumps({"code": "gsw", "name": "Bernese German"}))
    blk = {"repo": "gsw-be", "variety": "be", "bcp47": "gsw-CH-u-sd-chbe"}
    assert PR.language_json(d, dict(cfg, code="gsw", block=blk))["bcp47"] == "gsw-CH-u-sd-chbe"   # publish.bcp47 fills a gap


def test_allow_list():
    ok = ["profile/decisions.json", "profile/register/terms/x.json", "wiki/index.md", "wiki/grammar/a.md",
          "review_overview.md", "gen/gen_review_overview.md", "gen/gen001_notes.md", "_state.md"]
    no = ["gen/gen001.txt", "gen/gen001.align", "gen/gen001_footnotes.txt", "gen/gen_style_guide.md", "gen/gen001_style.md",
          "_learn/packs/gen001.md", "_learn/words.db", "_learn/links_eng.tsv", "_eval/local/x.md", "profile/bhsa_layer.json",
          ".tanakh/runs/GEN.json", "project.yaml", "STATUS.md", "CREDITS.md", "wiki-view.html", "rut/rut001_notes.md"]
    assert all(HF.allowed(r, {"rut"}) for r in ok), [r for r in ok if not HF.allowed(r, {"rut"})]
    assert not any(HF.allowed(r, {"rut"}) for r in no), [r for r in no if HF.allowed(r, {"rut"})]


def test_greek_spans():
    """FORMAT.md 3, New Testament books: the key is `clause` (or the line's own `first`), the end the clause's highest
    `last`, `/2` for a clause met again in the verse"""
    R = lambda seg, clause, first, last, v=1: dict(chapter=1, verse=v, seg=seg, clause=clause, first=first, last=last, words=[first])
    rows = [R(1, "49001001001", "49001001001", "49001001009"), R(2, "49001001010", "49001001010", "49001001013"),
            R(3, "49001001001", "49001001014", "49001001018"), R(1, None, "49001002001", "49001002004", v=2)]
    out = PR.spans(rows, lambda r: r["clause"] or r["first"])
    assert [k for k, _ in out[(1, 1)]] == ["49001001001-49001001018", "49001001010-49001001013", "49001001001-49001001018/2"]
    assert [k for k, _ in out[(1, 2)]] == ["49001002001-49001002004"]


def test_same_run():
    """a run record that differs only in the work copy's commit, the register's checksum and the screen's date is kept"""
    run = {"book": "LEV", "chapter": 25, "main": "main", "drafts": {"main": {
        "run": "main@2026-10-06", "code": "aaa", "register": "r1", "built": "2026-10-06",
        "screen": {"verbatim": "passed", "checked": "2026-12-01"}}}}
    d = tempfile.mkdtemp(); f = os.path.join(d, "LEV_025.json"); json.dump(run, open(f, "w"))
    new = json.loads(json.dumps(run)); m = new["drafts"]["main"]
    m.update(code="bbb", register="r2"); m["screen"]["checked"] = "2026-12-14"
    assert PR.same_run(f, new)
    m["screen"]["verbatim"] = "not needed"
    assert not PR.same_run(f, new)
    assert not PR.same_run(os.path.join(d, "none.json"), run)


def test_status_labels():
    lines = [f"!!<{x}: y>!!" for x in "ABCDE"]
    for h in (lines, {"ot": lines, "nt": []}):
        assert PR.status_labels({"block": {}, "project": {"header": h}}) == list("ABCDE")
    nt = [f"!!<{x}: y>!!" for x in "VWXYZ"]
    assert PR.status_labels({"block": {}, "project": {"header": {"ot": lines, "nt": nt}}}, "nt") == list("VWXYZ")


def test_apply_fresh_clone():
    """A fresh clone has only a local main: --apply makes approved from origin/approved and fast-forwards it."""
    g = lambda d, *a: subprocess.run(["git", "-C", d, *a], check=True, capture_output=True, text=True).stdout.strip()
    with tempfile.TemporaryDirectory() as t:
        src, bare, clone = (os.path.join(t, x) for x in ("src", "bare.git", "clone"))
        os.makedirs(src)
        g(src, "init", "-q", "-b", "main"); g(src, "config", "user.email", "t@t"); g(src, "config", "user.name", "t")
        open(os.path.join(src, "README.md"), "w").write("x\n")
        g(src, "add", "-A"); g(src, "commit", "-q", "-m", "seed"); g(src, "branch", "approved")
        subprocess.run(["git", "clone", "-q", "--bare", src, bare], check=True)
        subprocess.run(["git", "clone", "-q", bare, clone], check=True)
        g(clone, "config", "user.email", "t@t"); g(clone, "config", "user.name", "t")
        assert not g(clone, "branch", "--list", "approved")
        todo = {"chapters": {"RUT 1": ("changed", {"RUT/RUT_001.notes": "1:1\tE\t1\tx\n"})},
                "derived": {".tanakh/glosses.json": "{}\n"}}
        msgs, push = PR.apply(clone, {"new": [], "changed": [{}]}, {"publisher": {"login": "p"}}, todo)
        br = push[-1]
        assert push == ["main", "approved", br] and br.startswith("draft/"), push
        assert g(clone, "rev-parse", "approved") == g(clone, "rev-parse", "main")
        assert g(clone, "rev-parse", br + "^") == g(clone, "rev-parse", "main")
    with tempfile.TemporaryDirectory() as t:                  # a new repo built locally: approved at main, no remote
        g(t, "init", "-q", "-b", "main"); g(t, "config", "user.email", "t@t"); g(t, "config", "user.name", "t")
        open(os.path.join(t, "README.md"), "w").write("x\n")
        g(t, "add", "-A"); g(t, "commit", "-q", "-m", "template"); g(t, "branch", "approved")
        msgs, push = PR.apply(t, {"new": [], "changed": []}, {"publisher": {"login": "p"}},
                              {"chapters": {}, "derived": {".tanakh/glosses.json": "{}\n"}})
        assert push == ["main", "approved"] and g(t, "rev-parse", "approved") == g(t, "rev-parse", "main"), (push, msgs)


def test_init():
    """--init: the committed template (no uncommitted files), filled in, with main and approved; then --apply works on it"""
    g = lambda d, *a: subprocess.run(["git", "-C", d, *a], check=True, capture_output=True, text=True).stdout.strip()
    who = {f"GIT_{r}_{k}": "t@t" for r in ("AUTHOR", "COMMITTER") for k in ("NAME", "EMAIL")}
    old_env, old_gate = {k: os.environ.get(k) for k in who}, PR.gate
    os.environ.update(who); PR.gate = lambda *a, **k: []
    try:
        with tempfile.TemporaryDirectory() as t:
            bare, rev, new = (os.path.join(t, x) for x in ("review.git", "review", "xyz-ab"))
            subprocess.run(["git", "init", "-q", "--bare", bare], check=True); subprocess.run(["git", "clone", "-q", bare, rev], check=True, capture_output=True)
            PR.write(rev, {"template/README.md": "# Drafts (LANG_NAME)\n", "template/CODEOWNERS": "# @o/LANG_CODE\n", "template/.tanakh/layout.json": "{}\n"})
            g(rev, "add", "-A"); g(rev, "commit", "-q", "-m", "template")
            cfg = {"org": "o", "code": "xyz", "project": {"language_name": "Xyzish"}, "publisher": {"login": "p"},
                   "block": {"repo": "xyz-ab", "variety": "ab"}}
            bad, _ = PR.init_plan("p", new, cfg, rev)
            assert len(bad) == 2 and "bcp47" in bad[0] and "not on its remote" in bad[1], bad
            g(rev, "push", "-q", "origin", "HEAD:main")
            open(os.path.join(rev, "template", "stray.txt"), "w").write("not committed")
            cfg["block"].update(name="Abish Xyz", native="Äbisch", bcp47="xyz-x-ab")
            bad, info = PR.init_plan("p", new, cfg, rev)
            assert not bad, bad
            PR.init_repo(new, cfg, info)
            read = lambda f: open(os.path.join(new, f), encoding="utf-8").read()
            assert read("README.md") == "# Drafts (Abish Xyz)\n" and read("CODEOWNERS") == "# @o/xyz-ab\n"
            assert not os.path.exists(os.path.join(new, "stray.txt"))
            assert json.loads(read(".tanakh/language.json")) == {"code": "xyz", "variety": "ab", "name": "Abish Xyz", "native": "Äbisch", "bcp47": "xyz-x-ab"}
            assert json.loads(read(".tanakh/template.json"))["commit"] == g(rev, "rev-parse", "HEAD")
            assert g(new, "remote", "get-url", "origin") == "git@github.com:o/xyz-ab.git" and not g(new, "status", "--porcelain")
            _, push = PR.apply(new, {"new": [], "changed": []}, cfg, {"chapters": {}, "derived": {".tanakh/glosses.json": "{}\n"}})
            assert push == ["main", "approved"], push
            assert "exists" in PR.init_plan("p", new, cfg, rev)[0][0]
    finally:
        PR.gate = old_gate
        for k, v in old_env.items():
            os.environ.pop(k) if v is None else os.environ.__setitem__(k, v)
    assert PR.https_url("git@github.com:a/b.git") == PR.https_url("https://github.com/a/b.git") == "https://github.com/a/b"
    import project
    assert PR.status_labels({"block": {}, "project": {"header": project.DEFAULT_HEADER}}) == [
        "Status", "Translation", "Exegetical review", "Literary review", "Date of this version"]


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
    print("ok")
