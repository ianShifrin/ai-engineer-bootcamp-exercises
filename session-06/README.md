# Session 6: test sets

The examples from class. Your own work for this session goes in your Project 1 repository, not here.

Run everything from the top folder of the repository. If a script says your `.env` is missing something, run `python setup_check.py` first.

## Two prompts with the same score

Two system prompts for a helper in a made-up course, STAT 101:

- `prompt_patched.txt` was fixed one question at a time. Each time a question failed, its answer was added to the prompt.
- `prompt_syllabus.txt` has the course facts from the syllabus.

Run each prompt on the five questions the first one was written for, then on five new questions about the same course:

```
python session-06/two_prompts.py patched first
python session-06/two_prompts.py patched new
python session-06/two_prompts.py syllabus first
python session-06/two_prompts.py syllabus new
```

Each run makes five calls to your model. Before you run the second command, guess its score.

`saved_run.txt` has the output from December 2, in case your model is busy.

## The study buddy

The assistant from Session 5, with the rubric the class wrote.

| File | What it is |
| --- | --- |
| `study_buddy_prompt.txt` | Its system prompt |
| `study_buddy_rubric.md` | Four pass or fail criteria |
| `ask.py` | Sends it one message and prints the reply with a word count |
| `test_set.json` | Three finished test cases, one of each kind |
| `saved_replies.md` | Six real replies to score and argue about |

Try a message of your own:

```
python session-06/ask.py "What should I eat before an exam?"
```

Can you write a message that makes it fail one of the four criteria?
