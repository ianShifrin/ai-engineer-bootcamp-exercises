"""Session 8: ask the model a question, with or without a document in the prompt.

Run it from the session-08 folder:

    python ask.py "What did Somerville's Land Use Committee decide about accessory dwelling units at its November 19, 2026 meeting?"
    python ask.py "What did Somerville's Land Use Committee decide about accessory dwelling units at its November 19, 2026 meeting?" "docs/Minutes (1).pdf"

With a PDF, the text of the PDF is pasted into the prompt above the question.
It uses the same .env settings as the earlier sessions.
"""
import os
import sys

import pdfplumber
from dotenv import load_dotenv
from openai import OpenAI

SYSTEM_PROMPT = "You are a helpful assistant that answers questions about the City of Somerville, Massachusetts."

if len(sys.argv) < 2:
    sys.exit('Usage: python ask.py "your question" [pdf file]')
question = sys.argv[1]

# If a PDF was given, read its text and put it above the question.
prompt = question
if len(sys.argv) > 2:
    with pdfplumber.open(sys.argv[2]) as pdf:
        document_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    prompt = f"Here is a document:\n\n{document_text}\n\nQuestion: {question}"
    print(f"Pasted {sys.argv[2]} into the prompt ({len(document_text):,} characters).")

load_dotenv()
client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])

response = client.chat.completions.create(
    model=os.environ["LLM_MODEL"],
    max_tokens=300,
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ],
)

print()
print("Question:", question)
print()
print("Reply:", response.choices[0].message.content)
print()
print(f"Tokens in the prompt: {response.usage.prompt_tokens:,}")
print(f"Tokens in the reply:  {response.usage.completion_tokens:,}")