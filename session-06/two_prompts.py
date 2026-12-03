"""Run one of two prompts on a set of five questions and score the replies.

Run it from the top folder of the repository:
    python session-06/two_prompts.py patched first
    python session-06/two_prompts.py patched new
    python session-06/two_prompts.py syllabus first
    python session-06/two_prompts.py syllabus new

The first word picks the prompt: prompt_patched.txt or prompt_syllabus.txt.
The second word picks the questions: the first five, which the patched
prompt was written for, or five new ones about the same course.

A reply passes when it contains the right fact. The script checks that
by looking for a word or number in the reply, so nobody scores by eye.
"""

import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

HERE = Path(__file__).parent

# Each question comes with the words a right answer must contain (any one of them).
QUESTIONS = {
    "first": [
        ("When is the midterm?", ["22"]),
        ("What chapters does the midterm cover?", ["6"]),
        ("Can I use a calculator on the midterm?", ["non-graphing", "nongraphing", "non graphing"]),
        ("How much of my grade is the midterm?", ["25"]),
        ("Where are office hours?", ["214"]),
    ],
    "new": [
        ("What happens if I turn in homework late?", ["10 points", "ten points"]),
        ("Who is the TA?", ["marcus"]),
        ("When is the final exam?", ["15"]),
        ("Which textbook do we use?", ["openintro"]),
        ("What time does class meet?", ["1:30"]),
    ],
}

if len(sys.argv) != 3 or sys.argv[1] not in ["patched", "syllabus"] or sys.argv[2] not in QUESTIONS:
    print("Use it like this: python session-06/two_prompts.py patched first")
    print("The first word is patched or syllabus. The second word is first or new.")
    sys.exit(1)

prompt_name = sys.argv[1]
which_questions = sys.argv[2]
system_prompt = (HERE / f"prompt_{prompt_name}.txt").read_text(encoding="utf-8").strip()

# Read the key, the address and the model name from the nearest .env file.
load_dotenv()
if not (os.environ.get("LLM_API_KEY") and os.environ.get("LLM_BASE_URL") and os.environ.get("LLM_MODEL")):
    print("Your .env file is missing the key, the base URL or the model.")
    print("Run this from the top folder and follow what it prints, then try again:")
    print("    python setup_check.py")
    sys.exit(1)

client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"])

print(f"Prompt: prompt_{prompt_name}.txt   Questions: the {which_questions} five\n")
passed = 0
for question, right_words in QUESTIONS[which_questions]:
    response = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question},
        ],
        max_tokens=100,
    )
    reply = " ".join((response.choices[0].message.content or "(empty reply)").split())
    ok = any(word in reply.lower() for word in right_words)
    passed += ok
    print(f"{'pass' if ok else 'FAIL'}  {question}")
    print(f"      {reply}\n")
    time.sleep(1)  # a short pause so we don't send requests too fast

print(f"Score: {passed} of 5 gave the right fact")
