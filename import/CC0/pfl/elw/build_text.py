#!/usr/bin/env python3
"""Build this edition's text from the USFM files in source/ (Es lewennische Wort, Hosea-Malachi and the NT).

- text/<code>NNN.txt: one file per chapter, in the repo's chapter format (scripts/convert_usj.py):
  '===Book, chapter N===', '==heading==', '//N' poetry lines, inline 'vN' markers, notes as {T: …}.
- The edition's own cross-reference paragraphs (a \\m paragraph holding only '1: \\xt …\\xt* * 2: …' lists, no
  verse) are left out, and so are the alternate verse numbers (\\va … \\va*, the Luther numbering): the files
  already follow the Hebrew numbering (Joel 4 chapters, Malachi 3), as the repo does.
- Small capitals become capitals: the divine name H\\sc err\\sc* is »HERR«, as printed.
- The introduction (A7INT) and the glossary (A9GLO) have no chapters and are skipped.
- text/ is not in git (.gitignore): source/ is the text, this script rebuilds text/ from it.

Usage: python3 import/CC0/pfl/elw/build_text.py
"""
import glob, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from books import BY_CODE                                     # noqa: E402
from convert_usj import chapter_text, split_chapters, render  # noqa: E402
from usfm_usj import usfm_to_usj                              # noqa: E402

NAME = "Es lewennische Wort (ELW), Westpfälzisch-südsaarländische Bibel"
SOURCE = "Dieter Zimmer, USFM files in source/ (CC0)"
NFC = lambda s: unicodedata.normalize("NFC", s)


def clean(usfm):
    usfm = re.sub(r"\\va\s.*?\\va\*\s*", "", usfm)                      # alternate (Luther) verse numbers
    # small capitals (the divine name H\sc err\sc*) as capitals: »HERR«, distinct from »Herr« (lord)
    usfm = re.sub(r"(\w)\\sc\s(.*?)\\sc\*", lambda m: (m[1] + m[2]).upper(), usfm)
    out = []
    for line in usfm.splitlines():
        if line.startswith("\\m ") and "\\xt" in line and "\\v " not in line:
            continue                                                   # cross-reference list paragraph
        out.append(line)
    return "\n".join(out) + "\n"


def title_of(content, code):
    for c in content:
        if c.get("type") == "para" and c.get("marker") == "h":
            return re.sub(r"\s+", " ", render(c.get("content", []))).strip()
    return code


def main():
    out_dir = os.path.join(HERE, "text")
    os.makedirs(out_dir, exist_ok=True)
    total = 0
    for path in sorted(glob.glob(os.path.join(HERE, "source", "*.SFM"))):
        usfm = NFC(open(path, encoding="utf-8-sig").read())
        m = re.match(r"\\id (\w+)", usfm)
        code = m[1].lower() if m else None
        if code not in BY_CODE:
            continue                                                   # INT, GLO
        content = usfm_to_usj(clean(usfm))["content"]
        title = title_of(content, code)
        n = 0
        for number, items in split_chapters(content):
            text = chapter_text(NAME, SOURCE, code.upper(), title, number, items)
            open(os.path.join(out_dir, f"{code}{number:03d}.txt"), "w", encoding="utf-8").write(text)
            n += 1
        total += n
        print(f"{code}: {n} chapters")
    print(f"{total} chapters -> {out_dir}")


if __name__ == "__main__":
    main()
