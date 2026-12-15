"""Session 8: what comes out when you pull the text from a PDF page?

Run it from the session-08 folder. Give it a PDF, a page number, and a view:

    python pdf_text.py docs/20231101-Impact-Report-Camera-Ticket-Enforcement.pdf 1 plain
    python pdf_text.py docs/20231101-Impact-Report-Camera-Ticket-Enforcement.pdf 1 tables
    python pdf_text.py docs/Minutes_1.pdf 1 plain
    python pdf_text.py docs/Minutes_1.pdf 1 layout

The three views:
  plain   The text in the order it is stored inside the file.
  layout  The text placed where it sits on the page, using spaces.
  tables  Any tables found on the page, one row per line.

Use "all" as the page number to print every page.
"""
import sys

import pdfplumber
from pypdf import PdfReader

if len(sys.argv) != 4 or sys.argv[3] not in ("plain", "layout", "tables"):
    sys.exit("Usage: python pdf_text.py <pdf file> <page number or all> <plain, layout, or tables>")

pdf_file, page_choice, view = sys.argv[1], sys.argv[2], sys.argv[3]

page_count = len(PdfReader(pdf_file).pages)
if page_choice == "all":
    page_numbers = list(range(1, page_count + 1))
elif page_choice.isdigit() and 1 <= int(page_choice) <= page_count:
    page_numbers = [int(page_choice)]
else:
    sys.exit(f"This PDF has {page_count} pages. Give a page number from 1 to {page_count}, or all.")

for page_number in page_numbers:
    print(f"===== {pdf_file}, page {page_number}, {view} view =====")

    if view == "plain":
        # pypdf reads the text in the order it is stored in the file.
        page = PdfReader(pdf_file).pages[page_number - 1]
        print(page.extract_text())

    else:
        # pdfplumber looks at where each character sits on the page.
        with pdfplumber.open(pdf_file) as pdf:
            page = pdf.pages[page_number - 1]
            if view == "layout":
                lines = page.extract_text(layout=True).splitlines()
                # Skip the blank lines so the page fits on screen.
                print("\n".join(line.rstrip() for line in lines if line.strip()))
            else:
                tables = page.extract_tables()
                if not tables:
                    print("No tables found on this page.")
                for table_number, table in enumerate(tables, start=1):
                    print(f"--- Table {table_number} ---")
                    for row in table:
                        cells = [(cell or "").replace("\n", " ") for cell in row]
                        print(" | ".join(cells))
    print()
