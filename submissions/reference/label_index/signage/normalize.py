from unicodedata import normalize


def key(text):
    return " ".join(normalize("NFKC", text).casefold().split())
