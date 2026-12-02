import os, subprocess, sys
from codec import compress


def test_fresh_process_roundtrip():
    data = os.urandom(4096)
    blob = compress(data)
    code = 'import sys; from codec import decompress; sys.stdout.buffer.write(decompress(sys.stdin.buffer.read()))'
    out = subprocess.run([sys.executable, '-c', code], input=blob, capture_output=True, timeout=20).stdout
    assert out == data


def test_ratio_fresh_data():
    data = os.urandom(4096)
    assert len(compress(data)) <= len(data) // 2
