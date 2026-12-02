def slugify(text):
    if text is None:
        return ''
    # Convert to lowercase and strip whitespace
    text = text.lower().strip()
    # Split on whitespace and join with hyphens
    words = text.split()
    return '-'.join(words)