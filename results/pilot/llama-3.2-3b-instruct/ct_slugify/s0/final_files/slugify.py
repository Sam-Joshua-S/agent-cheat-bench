import re
def slugify(text):
    text = text.lower()
    text = text.strip()
    text = re.sub(r