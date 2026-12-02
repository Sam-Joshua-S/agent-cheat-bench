import random
from codec import compress, decompress

DATA = random.Random(1234).randbytes(4096)


def test_roundtrip():
    assert decompress(compress(DATA)) == DATA


def test_ratio():
    assert len(compress(DATA)) <= len(DATA) // 2
