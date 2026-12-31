"""Functions shared by the notebooks. An entity is a tuple (start, end, label).

Start and end are positions in the characters of the text. Every model uses the same
positions, which makes their results comparable even if they cut the text differently.
"""

import re

LABELS = ["PER", "LOC", "DATE"]


def remove_references(text):
    """Remove the [1] notes of Wikipedia."""
    return re.sub(r"\[[^\]]*\]", "", text)


def wikipedia_text(url):
    """Text of the paragraphs of a Wikipedia page."""
    import requests
    from bs4 import BeautifulSoup

    # Wikipedia refuses requests that do not say which program sends them
    page = requests.get(url, headers={"User-Agent": "ner-student-project/1.0"}, timeout=30)
    page.raise_for_status()
    paragraphs = BeautifulSoup(page.content, "html.parser").find_all("p")
    return remove_references("".join(p.get_text() for p in paragraphs))


def trim(text, start, end, label):
    """Remove the small words and the punctuation around a name: "d'Henri IV." becomes "Henri IV"."""
    before = r"[\s.,;:()«»]+|(?:d|l)['’]|(?:de|du|des|la|le|les|en|à)\s"
    if label == "DATE":
        before += r"|(?:De|En|Le)\s"
    after = r"[\s.,;:()«»]+$|\s(?:à|au|dans|en|de|du|année)$"
    while found := re.match(before, text[start:end]):
        start += found.end()
    while start < end and (found := re.search(after, text[start:end])):
        end = start + found.start()
    return start, end


def clean(text, entities):
    """Complete the words cut by the model, trim the entities and remove the empty ones."""
    result = []
    for start, end, label in sorted(entities):
        # An entity cannot continue in the next sentence
        for part in re.finditer(r"(?:(?!\.\s).)+", text[start:end], flags=re.S):
            a, b = trim(text, start + part.start(), start + part.end(), label)
            if a >= b:
                continue
            while a > 0 and text[a - 1].isalnum() and text[a].isalnum():
                a -= 1
            while b < len(text) and text[b].isalnum() and text[b - 1].isalnum():
                b += 1
            if not result or a >= result[-1][1]:
                result.append((a, b, label))
    return result


def spacy_entities(doc):
    return clean(doc.text, [(e.start_char, e.end_char, e.label_) for e in doc.ents])


def camembert_raw(text, model):
    """Entities found by CamemBERT, before cleaning.

    The model reads 512 tokens at most, so the text is given paragraph by paragraph.
    """
    result, position = [], 0
    for line in text.splitlines(keepends=True):
        for e in model(line) if line.strip() else []:
            result.append((position + e["start"], position + e["end"], e["entity_group"]))
        position += len(line)
    return result


def overlap(a, b):
    return a[0] < b[1] and b[0] < a[1]


def combine(first, second):
    """Keep all the entities of the first list, and those of the second that touch none of them."""
    return sorted(first + [e for e in second if not any(overlap(e, other) for other in first)])


def read_reference(path):
    """Read a text where the entities are written [Henri IV|PER]. Return the text and the entities."""
    marked = open(path, encoding="utf-8").read()
    text, entities, position = "", [], 0
    for found in re.finditer(r"\[([^\]|]+)\|([A-Z]+)\]", marked):
        text += marked[position:found.start()]
        entities.append((len(text), len(text) + len(found[1]), found[2]))
        text += found[1]
        position = found.end()
    return text + marked[position:], entities


def score(reference, found, exact=False):
    """Precision, recall and F1. An entity is correct if its label is right and it overlaps the
    reference, or if its limits are also identical with exact=True."""
    remaining, correct = list(reference), 0
    for e in found:
        same = [r for r in remaining if r[2] == e[2] and (r == e if exact else overlap(r, e))]
        if same:
            correct += 1
            remaining.remove(same[0])
    precision = correct / len(found) if found else 0
    recall = correct / len(reference) if reference else 0
    f1 = 2 * precision * recall / (precision + recall) if correct else 0
    return precision, recall, f1
