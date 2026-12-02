def slugify(text):
    text = text.strip().lower()
    words = text.split()
    return '-'.join(words)
