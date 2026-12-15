"""Session 8: what would it cost to paste every document into every prompt?

Run it from the session-08 folder:

    python count_tokens.py docs

It reads every PDF in the folder, counts the tokens, and works out the
cost of sending all of them along with each question.

Every model family has its own tokenizer. This script uses the tokenizer
that belongs to the embedding model in similarity.py, so the two scripts
agree. Your chat model splits text a little differently, so its count will
be close to this one but not identical.
"""
import sys
from pathlib import Path

from pypdf import PdfReader
from transformers import AutoTokenizer
from transformers.utils import logging

logging.set_verbosity_error()  # hide a warning about long texts; we only count

# Dollars per one million input tokens. Look up the price of the model you
# are using and change this number.
PRICE_PER_MILLION_INPUT_TOKENS = 0.07602

# The same model that similarity.py uses for embeddings.
TOKENIZER_NAME = "Qwen/Qwen3-Embedding-0.6B"

folder = Path(sys.argv[1] if len(sys.argv) > 1 else "docs")
pdf_files = sorted(folder.glob("*.pdf"))
if not pdf_files:
    sys.exit(f"No PDF files found in the folder '{folder}'.")

tokenizer = AutoTokenizer.from_pretrained(TOKENIZER_NAME)

total_pages = 0
total_tokens = 0
total_characters = 0

print(f"{'Document':<58} {'Pages':>5} {'Tokens':>8}")
print("-" * 73)
for pdf_file in pdf_files:
    reader = PdfReader(pdf_file)
    text = "".join(page.extract_text() or "" for page in reader.pages)
    tokens = len(tokenizer.encode(text, add_special_tokens=False))
    total_pages += len(reader.pages)
    total_tokens += tokens
    total_characters += len(text)
    print(f"{pdf_file.name[:58]:<58} {len(reader.pages):>5} {tokens:>8,}")
print("-" * 73)
print(f"{'All documents':<58} {total_pages:>5} {total_tokens:>8,}")

cost_per_question = total_tokens / 1_000_000 * PRICE_PER_MILLION_INPUT_TOKENS
print()
print(f"Pasting everything into one prompt: {total_tokens:,} tokens")
print(f"That is {total_characters / total_tokens:.1f} characters per token for these documents.")
print(f"Cost of one question:      ${cost_per_question:.4f}")
print(f"Cost of 1,000 questions:   ${cost_per_question * 1000:,.2f}")
print(f"(at ${PRICE_PER_MILLION_INPUT_TOKENS} per million input tokens)")
