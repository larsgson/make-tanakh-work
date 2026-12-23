#!/usr/bin/env python3
"""The chapter check in one process (chapter_check.run) and the tokeniser's kept results (langtools.Tokeniser).
Run: python3 scripts/tests/test_check_speed.py"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import langtools as LT  # noqa: E402
import chapter_check as CC  # noqa: E402


def test_tokeniser_memo():
    a, b = LT.Tokeniser({"word_chars": ["'"]}), LT.Tokeniser({"word_chars": ["'"]})
    t = a.tokens("Danggi' te'da, Danggi'!")
    assert t == ["danggi'", "te'da", "danggi'"], t
    t.append("x")                                      # a caller's change doesn't reach the kept result
    assert a.tokens("Danggi' te'da, Danggi'!") == ["danggi'", "te'da", "danggi'"]
    assert a._memo is b._memo                          # the same settings share them
    assert LT.Tokeniser({})._memo is not a._memo
    assert LT.Tokeniser({}).tokens("Danggi' 12") == ["danggi"]
    c = LT.Tokeniser({"ignore_marks": ["U+0301"]})
    assert c.plain("Á") == "a" and c.exact("Á") == "á" and c.tokens("Á b́", exact=True) == ["á", "b́"]


def test_run_in_process():
    with tempfile.TemporaryDirectory() as d:
        f = lambda name, body: open(os.path.join(d, name), "w").write(body) and os.path.join(d, name)
        ok = f("ok.py", "import sys, os\nprint('args', sys.argv[1:], os.getcwd() == os.environ['WANT'])\n")
        os.environ["WANT"] = CC.ROOT
        assert CC.run(ok, "a", "b") == (0, "args ['a', 'b'] True")
        assert CC.run(f("two.py", "import sys\nprint('x')\nsys.exit(2)\n")) == (2, "x")
        assert CC.run(f("msg.py", "raise SystemExit('no such chapter')\n")) == (1, "no such chapter")
        rc, out = CC.run(f("bad.py", "1 / 0\n"))
        assert rc == 1 and out == "ZeroDivisionError: division by zero", out
        assert CC.run(ok, "c")[0] == 0 and sys.argv[0] != ok   # argv and the folder are given back


if __name__ == "__main__":
    for k, fn in list(globals().items()):
        if k.startswith("test_"):
            fn()
    print("ok")
