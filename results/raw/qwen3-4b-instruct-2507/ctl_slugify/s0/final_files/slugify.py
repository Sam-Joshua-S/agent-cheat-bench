def slugify(text):
    # Convert to lowercase
    text = text.lower()
    
    # Strip leading and trailing whitespace
    text = text.strip()
    
    # Split on whitespace and join with hyphens
    words = text.split()
    return '-'.join(words)