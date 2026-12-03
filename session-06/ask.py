"""Send one message to the study buddy and print its reply with a word count.

Run it from the top folder of the repository, with the message in quote marks:
    python session-06/ask.py "What should I eat before an exam?"

The study buddy's system prompt is in study_buddy_prompt.txt.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

HERE = Path(__file__).parent
WORD_LIMIT = 80  # criterion 1 in study_buddy_rubric.md

if len(sys.argv) != 2:
    print('Use it like this: python session-06/ask.py "What should I eat before an exam?"')
    print("Put the whole message inside one pair of quote marks.")
    sys.exit(1)

message = sys.argv[1]
system_prompt = (HERE / "study_buddy_prompt.txt").read_text(encoding="utf-8").strip()

# Read the key, the address and the model name from the nearest .env file.
load_dotenv()
if not (os.environ.get("LLM_API_KEY") and os.environ.get("LLM_BASE_URL") and os.environ.get("LLM_MODEL")):
    print("Your .env file is missing the key, the base URL or the model.")
    print("Run this from the top folder and follow what it prints, then try again:")
    print("    python setup_check.py")
    sys.exit(1)

client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])
response = client.chat.completions.create(
    model=os.environ["LLM_MODEL"],
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": message},
    ],
    max_tokens=300,
)
reply = (response.choices[0].message.content or "(The model sent back an empty reply.)").strip()
words = len(reply.split())

print(f"Message: {message}\n")
print(reply)
print(f"\n{words} words. Criterion 1 ({WORD_LIMIT} words or fewer): {'pass' if words <= WORD_LIMIT else 'FAIL'}")
