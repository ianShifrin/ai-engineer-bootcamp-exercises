"""Session 9: score a search with precision and recall.

Run it from the session-09 folder. Give it a kind of search:

    python score.py shared_words
    python score.py meaning
    python score.py keyword
    python score.py hybrid

It asks every question in questions.csv, looks at the chunks the search
returned, and compares them with where the answer really is.

To compare all four kinds of search in one table:

    python score.py all

Add --k to change how many chunks the search returns for each question
(4 if you leave it off):

    python score.py meaning --k 8

How a search is scored:
  questions.csv says where each answer is found, as a file and a page,
  like parking-permit-regulations.pdf#3. A chunk the search returned is
  relevant when it comes from that file and covers that page.

  Recall:    of the places that hold the answer, what share did the search find?
  Precision: of the chunks the search returned, what share were relevant?
"""
import argparse
import csv
from pathlib import Path

from search import MODES, load_chunks, load_vectors, search

QUESTIONS_FILE = Path(__file__).parent / "questions.csv"


def read_questions():
    """Read questions.csv. The sources column becomes a list of (file, page)."""
    questions = []
    with open(QUESTIONS_FILE, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            places = []
            for place in row["sources"].split(";"):
                if place.strip():
                    source, page = place.strip().split("#")
                    places.append((source, int(page)))
            row["places"] = places
            questions.append(row)
    return questions


def covers(chunk, place):
    """True when the chunk comes from the place's file and includes its page."""
    source, page = place
    return chunk["source"] == source and chunk["page"] <= page <= chunk["last_page"]


def recall_and_precision(found, places):
    """Score one search. `found` is the chunks it returned, `places` is where the answer is."""
    places_found = [place for place in places if any(covers(chunk, place) for chunk in found)]
    relevant_chunks = [chunk for chunk in found if any(covers(chunk, place) for place in places)]
    recall = len(places_found) / len(places)
    precision = len(relevant_chunks) / len(found) if found else 0.0
    return recall, precision


def score_search(mode, k, chunks, vectors, questions, show=True):
    """Run one kind of search on every question that has sources. Return the two averages."""
    if show:
        print(f"Search: {mode}, {k} chunks for each question")
        print()
        print(f"{'Id':<5} {'Recall':<7} {'Precision':<10} Question")
        print("-" * 100)
    recalls = []
    precisions = []
    for row in questions:
        if not row["places"]:
            continue  # the documents can't answer this one, so there is nothing to find
        found = [chunk for chunk, _ in search(row["question"], mode, chunks, vectors, k)]
        recall, precision = recall_and_precision(found, row["places"])
        recalls.append(recall)
        precisions.append(precision)
        if show:
            print(f"{row['id']:<5} {recall:<7.2f} {precision:<10.2f} {row['question']}")
    average_recall = sum(recalls) / len(recalls)
    average_precision = sum(precisions) / len(precisions)
    if show:
        print("-" * 100)
        print(f"{'Avg':<5} {average_recall:<7.2f} {average_precision:<10.2f} over {len(recalls)} questions")
        skipped = len(questions) - len(recalls)
        if skipped:
            print()
            print(f"{skipped} questions have no sources, because the documents can't answer them. They are not scored here.")
    return average_recall, average_precision


def main():
    parser = argparse.ArgumentParser(description="Score a search with precision and recall.")
    parser.add_argument("mode", choices=MODES + ["all"])
    parser.add_argument("--k", type=int, default=4, help="how many chunks the search returns for each question")
    args = parser.parse_args()

    chunks = load_chunks()
    questions = read_questions()
    needs_vectors = args.mode in ("meaning", "hybrid", "all")
    vectors = load_vectors(chunks) if needs_vectors else None

    if args.mode != "all":
        score_search(args.mode, args.k, chunks, vectors, questions)
        return

    print(f"{args.k} chunks for each question")
    print()
    print(f"{'Search':<14} {'Recall':<7} Precision")
    print("-" * 32)
    for mode in MODES:
        recall, precision = score_search(mode, args.k, chunks, vectors, questions, show=False)
        print(f"{mode:<14} {recall:<7.2f} {precision:.2f}")


if __name__ == "__main__":
    main()
