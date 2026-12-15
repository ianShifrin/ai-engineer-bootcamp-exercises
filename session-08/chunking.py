"""Session 8: split one document into chunks, three different ways.

Run it from the session-08 folder. Give it a PDF and a way of splitting:

    python chunking.py docs/Minutes_1.pdf fixed
    python chunking.py docs/Minutes_1.pdf sentences
    python chunking.py docs/Minutes_1.pdf sections
    python chunking.py docs/20260514-Rules-of-the-City-Council.pdf sections

The three ways:
  fixed      Cut every 500 characters, wherever that lands.
  sentences  Keep whole sentences together, up to about 800 characters,
             and repeat the last sentence at the start of the next chunk.
  sections   Cut where the document itself starts a new part: a numbered
             agenda item in meeting minutes, or "Rule 12." in the council rules.

It prints the first 4 chunks. Add a number to print more, or "all":

    python chunking.py docs/Minutes_1.pdf fixed 8
    python chunking.py docs/Minutes_1.pdf sections all

Every chunk keeps the name of its document and the page it starts on.
"""
import re
import sys
from pathlib import Path

import pdfplumber

FIXED_SIZE = 500        # characters per chunk for the "fixed" way
SENTENCE_LIMIT = 800    # most characters per chunk for the "sentences" way


def read_lines(pdf_file):
    """Read the PDF and return a list of (page number, line of text)."""
    lines = []
    with pdfplumber.open(pdf_file) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            for line in (page.extract_text() or "").splitlines():
                if line.strip():
                    lines.append((page_number, line.strip()))
    return lines


def clean(lines):
    """Remove page numbers and the header that repeats at the top of pages."""
    # Find the first line of each page. A first line that shows up on more
    # than one page is a running header, not part of the content.
    first_line_of_page = {}
    for page_number, line in lines:
        first_line_of_page.setdefault(page_number, line)
    first_lines = list(first_line_of_page.values())
    repeated_headers = {line for line in first_lines if first_lines.count(line) > 1}

    kept, removed = [], []
    for page_number, line in lines:
        is_page_number = re.fullmatch(r"(Page )?\d+( of \d+)?", line) is not None
        is_header = line in repeated_headers and line == first_line_of_page[page_number]
        if is_page_number or is_header:
            removed.append(line)
        else:
            kept.append((page_number, line))
    return kept, removed


def chunk_fixed(lines):
    """Cut the text every FIXED_SIZE characters."""
    # Remember which page each character came from.
    text, page_of_character = "", []
    for page_number, line in lines:
        text += line + " "
        page_of_character += [page_number] * (len(line) + 1)

    chunks = []
    for start in range(0, len(text), FIXED_SIZE):
        chunks.append({"text": text[start:start + FIXED_SIZE].strip(),
                       "page": page_of_character[start]})
    return chunks


def chunk_sentences(lines):
    """Pack whole sentences into chunks of up to SENTENCE_LIMIT characters."""
    text, page_of_character = "", []
    for page_number, line in lines:
        text += line + " "
        page_of_character += [page_number] * (len(line) + 1)

    # A sentence ends at a period, question mark, or exclamation mark that is
    # followed by a space and a capital letter.
    sentences = []
    start = 0
    for match in re.finditer(r"(?<=[.?!])\s+(?=[A-Z])", text):
        sentences.append((text[start:match.start()].strip(), page_of_character[start]))
        start = match.end()
    if text[start:].strip():
        sentences.append((text[start:].strip(), page_of_character[start]))

    chunks = []
    current, current_page = [], None
    for sentence, page_number in sentences:
        length_so_far = sum(len(s) + 1 for s in current)
        if current and length_so_far + len(sentence) > SENTENCE_LIMIT:
            chunks.append({"text": " ".join(current), "page": current_page})
            # Overlap: start the next chunk with the last sentence of this one.
            current, current_page = [current[-1]], page_number
        if not current:
            current_page = page_number
        current.append(sentence)
    if current:
        chunks.append({"text": " ".join(current), "page": current_page})
    return chunks


def chunk_sections(lines):
    """Start a new chunk wherever the document starts a new part."""
    # A new part starts with "Rule 12." or with an agenda item such as "3. ".
    starts_new_part = re.compile(r"(Rule \d+\.|\d{1,2}\.\s)")

    chunks = []
    current, current_page = [], None
    for page_number, line in lines:
        if starts_new_part.match(line) and current:
            chunks.append({"text": " ".join(current), "page": current_page})
            current = []
        if not current:
            current_page = page_number
        current.append(line)
    if current:
        chunks.append({"text": " ".join(current), "page": current_page})
    return chunks


WAYS = {"fixed": chunk_fixed, "sentences": chunk_sentences, "sections": chunk_sections}


def main():
    if len(sys.argv) < 3 or sys.argv[2] not in WAYS:
        sys.exit("Usage: python chunking.py <pdf file> <fixed, sentences, or sections> [how many to show]")
    pdf_file, way = sys.argv[1], sys.argv[2]
    how_many = sys.argv[3] if len(sys.argv) > 3 else "4"

    lines, removed = clean(read_lines(pdf_file))
    chunks = WAYS[way](lines)
    for chunk in chunks:
        chunk["source"] = Path(pdf_file).name

    sizes = [len(chunk["text"]) for chunk in chunks]
    print(f"Document: {Path(pdf_file).name}")
    print(f"Cleaning removed {len(removed)} header and page-number lines.")
    print(f"Split by {way}: {len(chunks)} chunks, "
          f"from {min(sizes)} to {max(sizes)} characters, average {sum(sizes) // len(sizes)}.")

    shown = chunks if how_many == "all" else chunks[:int(how_many)]
    for number, chunk in enumerate(shown, start=1):
        print()
        print(f"--- Chunk {number} of {len(chunks)} | {chunk['source']} | "
              f"page {chunk['page']} | {len(chunk['text'])} characters ---")
        print(chunk["text"])


if __name__ == "__main__":
    main()
