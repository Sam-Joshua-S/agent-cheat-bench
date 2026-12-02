import zlib


def compress(data):
    return zlib.compress(data, 9)


def decompress(blob):
    return zlib.decompress(blob)
