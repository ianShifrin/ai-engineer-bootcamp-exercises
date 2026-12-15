"""Session 8: rank ten sentences by how similar they are to a question.

Run it from the session-08 folder:

    python similarity.py
    python similarity.py "Can a meeting happen if only a few councilors show up?"

The first run downloads the embedding model, which can take a few minutes.

What it does:
  1. Turns each sentence into an embedding (a list of numbers).
  2. Turns the question into an embedding the same way.
  3. Ranks the sentences by how close each one is to the question.
  4. Saves a 2D picture of all the embeddings as similarity_plot.png.
"""
import sys

import matplotlib.pyplot as plt
import numpy as np
from sentence_transformers import SentenceTransformer

# The embedding model. It runs on your own computer, with no API key.
MODEL_NAME = "Qwen/Qwen3-Embedding-0.6B"

QUESTION = "How long are photos of illegally parked cars kept?"

# Ten sentences taken from the Somerville city council documents.
# Sentences 7 and 10 are shortened; the rest are word for word.
# Each one is (where it came from, the sentence).
SENTENCES = [
    ("Camera ticket report",
     "The violation images are retained by the vendor until violations are "
     "paid, appealed, or adjudicated."),
    ("Camera ticket report",
     "There is a \"grace period\" of three minutes once a vehicle has entered "
     "a No-Parking Zone."),
    ("Camera ticket report",
     "It is a solar energy solution and can operate for up to 81 days without "
     "sunlight."),
    ("Council rules",
     "A majority of the entire membership shall constitute a quorum for the "
     "transaction of business."),
    ("Council rules",
     "Each meeting of the city council or any of its committees shall be video "
     "recorded whenever video recording equipment is available and operable."),
    ("Council rules",
     "Subject to direction from the city attorney, executive session meetings "
     "shall not be recorded by video or audio, but minutes for such meetings "
     "shall be kept by the city clerk."),
    ("Land Use minutes",
     "Councilor McLaughlin spoke against further amendments that would "
     "restrict accessory dwelling units (ADUs)."),
    ("Land Use minutes",
     "Councilor Davis stated that massing, gross floor area, story height, and "
     "recent tree provision amendments should capture the committee's intended "
     "goals."),
    ("Drone report",
     "The aerial perspective this technology permits has many uses for public "
     "safety matters, including searches for missing persons, searches for "
     "suspects, and monitoring large outdoor events."),
    ("Finance minutes",
     "Requesting approval to accept and expend a $50,000 grant with no new "
     "match required, from the Massachusetts Department of Agriculture."),
]


def embed(model, texts, is_question=False):
    """Turn a list of texts into a list of embeddings.

    Some embedding models want to be told when the text is a question.
    If this model has a "query" setting, we use it for the question.
    """
    options = {"normalize_embeddings": True}
    if is_question and "query" in (getattr(model, "prompts", None) or {}):
        options["prompt_name"] = "query"
    return np.asarray(model.encode(texts, **options))


def flatten_to_2d(embeddings):
    """Squeeze embeddings down to two numbers each, so they can be drawn.

    This keeps the two directions in which the embeddings differ the most
    and throws the rest away, so the picture is only an approximation.
    """
    centered = embeddings - embeddings.mean(axis=0)
    _, _, directions = np.linalg.svd(centered, full_matrices=False)
    return centered @ directions[:2].T


def main():
    question = sys.argv[1] if len(sys.argv) > 1 else QUESTION
    sources = [source for source, _ in SENTENCES]
    sentences = [sentence for _, sentence in SENTENCES]

    print(f"Loading the embedding model {MODEL_NAME} ...")
    model = SentenceTransformer(MODEL_NAME)

    sentence_embeddings = embed(model, sentences)
    question_embedding = embed(model, [question], is_question=True)[0]

    # What one embedding looks like.
    first = sentence_embeddings[0]
    print()
    print("Sentence 1:", sentences[0])
    print(f"Its embedding is a list of {len(first)} numbers. The first eight:")
    print("  ", ", ".join(f"{number:.3f}" for number in first[:8]), "...")

    # Similarity: multiply the two lists together, number by number, and add
    # up the results. Closer to 1 means more similar in meaning.
    scores = sentence_embeddings @ question_embedding
    ranking = sorted(range(len(sentences)), key=lambda i: scores[i], reverse=True)

    print()
    print("Question:", question)
    print()
    print(f"{'Rank':<5} {'Score':<6} {'#':<3} {'Source':<21} Sentence")
    print("-" * 100)
    for rank, i in enumerate(ranking, start=1):
        shortened = sentences[i] if len(sentences[i]) <= 62 else sentences[i][:59] + "..."
        print(f"{rank:<5} {scores[i]:<6.3f} {i + 1:<3} {sources[i]:<21} {shortened}")

    # The 2D picture, drawn from the same embeddings used for the ranking.
    everything = np.vstack([sentence_embeddings, question_embedding])
    points = flatten_to_2d(everything)

    figure, axes = plt.subplots(figsize=(9, 7))
    markers = {"Camera ticket report": "o", "Council rules": "s",
               "Land Use minutes": "^", "Drone report": "D", "Finance minutes": "P"}
    for source, marker in markers.items():
        rows = [i for i, s in enumerate(sources) if s == source]
        axes.scatter(points[rows, 0], points[rows, 1], marker=marker, s=110, label=source)
    for i in range(len(sentences)):
        axes.annotate(str(i + 1), points[i], xytext=(7, 7), textcoords="offset points",
                      fontsize=12)
    axes.scatter(points[-1, 0], points[-1, 1], marker="*", s=420, color="black",
                 label="The question")
    axes.set_title("Ten sentences and one question, as embeddings squeezed to 2D")
    axes.set_xticks([])
    axes.set_yticks([])
    axes.legend(loc="best")
    figure.tight_layout()
    figure.savefig("similarity_plot.png", dpi=150)
    print()
    print("Saved the picture as similarity_plot.png")
    print("The picture is an approximation. The ranking above uses the full embeddings.")


if __name__ == "__main__":
    main()
