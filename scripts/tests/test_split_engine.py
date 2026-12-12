#!/usr/bin/env python3
"""The pinned split engine (scripts/split_engine/, bcv-commons split engine; docs/sources.md): its files as published
(SHA256SUMS, itself pinned), and morphs.py using it. Run: python3 scripts/tests/test_split_engine.py"""
import hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "split_engine")
VERSION = "1.0.0"
SUMS = "46fcd8ade09a1635824a41ccc8a780d3af723aa2b33ce5eac0912bf9ae0b1a31"   # sha256 of 1.0.0/SHA256SUMS (HF v1.0.0)
sys.path.insert(0, os.path.join(HERE, ".."))


def sha(f):
    return hashlib.sha256(open(os.path.join(ENGINE, f), "rb").read()).hexdigest()


def test_files_as_published():
    assert sha("SHA256SUMS") == SUMS
    for line in open(os.path.join(ENGINE, "SHA256SUMS"), encoding="utf-8"):
        h, f = line.split()
        assert sha(f) == h, f
    assert open(os.path.join(ENGINE, "VERSION")).read().strip() == VERSION


def test_morphs_uses_it():
    import morphs, bcv_segment
    assert bcv_segment.VERSION == VERSION
    for n in ("CH", "REDUP", "TONE_CANDIDATES", "detect_tone", "Morph", "clusters", "ToneSpec", "ToneMorph", "Segmenter"):
        assert getattr(morphs, n) is getattr(bcv_segment, n), n


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
    print("ok")
