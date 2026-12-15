# Session 8: Hallucination, Document Parsing & Chunking

Four short scripts used in class. They read PDFs from a folder named `docs`
inside this folder.

## Setup

Install what the scripts need:

    pip install pypdf pdfplumber numpy matplotlib sentence-transformers

Run every command below from inside the `session-08` folder.

## 1. What does it cost to paste everything into the prompt?

    python count_tokens.py docs

Change `PRICE_PER_MILLION_INPUT_TOKENS` at the top of the file to the price
of the model you use.

## 2. Rank sentences by similarity to a question

    python similarity.py
    python similarity.py "Can a meeting happen if only a few councilors show up?"

The first run downloads the embedding model, which can take a few minutes.
The script also saves a picture, `similarity_plot.png`.

## 3. What comes out of a PDF?

    python pdf_text.py docs/20231101-Impact-Report-Camera-Ticket-Enforcement.pdf 1 plain
    python pdf_text.py docs/20231101-Impact-Report-Camera-Ticket-Enforcement.pdf 1 tables
    python pdf_text.py docs/Minutes_1.pdf 1 plain
    python pdf_text.py docs/Minutes_1.pdf 1 layout

To print a whole document, use `all` in place of the page number:

    python pdf_text.py docs/Minutes_1.pdf all layout

## 4. Split a document into chunks

    python chunking.py docs/Minutes_1.pdf fixed
    python chunking.py docs/Minutes_1.pdf sentences
    python chunking.py docs/Minutes_1.pdf sections
    python chunking.py docs/20260514-Rules-of-the-City-Council.pdf sections

Add a number or `all` at the end to choose how many chunks are printed:

    python chunking.py docs/Minutes_1.pdf sections all
