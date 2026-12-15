"""Session 9: search the Larkhaven sample documents four ways.

Run it from the session-09 folder. Give it a question and a kind of search:

    python search.py "How long do I have to fight a parking ticket?" shared_words
    python search.py "How long do I have to fight a parking ticket?" meaning
    python search.py "How long do I have to fight a parking ticket?" keyword
    python search.py "How long do I have to fight a parking ticket?" hybrid

The four kinds of search:
  meaning (Default) Turn the question into an embedding and find the chunks whose
                    embeddings are closest to it.
  shared_words      Count how many of the question's words each chunk contains.
                    This is the search your Project 2 starter begins with.
  keyword           Like shared_words, but a rare word counts for more than a
                    common one.
  hybrid            Run meaning and keyword, then merge the two lists by rank.



Options you can add at the end:
  --k 8                                   show 8 results (4 if you leave it off)
  --only parking-permit-regulations.pdf   search one document only
  --full                                  print each chunk's whole text

The chunks are in chunks.json: the three sample documents, cut every 500
characters, the way the Project 2 starter cuts them before you improve it.
The first meaning or hybrid search downloads the
embedding model and embeds every chunk, which takes a minute or two. The
embeddings are saved in vectors.npz, so later searches start right away.
"""
import argparse
import json
import math
import re
import time
from pathlib import Path

import numpy as np

FOLDER = Path(__file__).parent
CHUNKS_FILE = FOLDER / "chunks.json"
VECTORS_FILE = FOLDER / "vectors.npz"

# The embedding model. It runs on your own computer, with no API key.
MODEL_NAME = "BAAI/bge-small-en-v1.5"

MODES = ["shared_words", "meaning", "keyword", "hybrid"]


# ---------- Reading the chunks and embedding them ----------

def load_chunks():
    """Read chunks.json. Each chunk has an id, a source (its file), a page,
    a last_page and its text."""
    return json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))


_model = None  # the embedding model, loaded the first time it is needed


def load_model():
    """Load the embedding model. The first time ever, this downloads it."""
    global _model
    if _model is None:
        try:
            from fastembed import TextEmbedding
        except ImportError:
            raise SystemExit("❌ The fastembed package is not installed. Run: pip install fastembed")
        _model = TextEmbedding(MODEL_NAME)
    return _model


def embed_texts(texts, is_question=False):
    """Turn a list of texts into embeddings, one row of numbers for each text.

    Some embedding models treat a question differently from a passage, so we
    tell the model which one it is getting.
    """
    model = load_model()
    rows = model.query_embed(texts) if is_question else model.embed(texts)
    vectors = np.array(list(rows))
    # Make every vector length 1. Then multiplying two vectors together,
    # number by number, and adding up the results gives their cosine
    # similarity: close to 1 means they point the same way.
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


def load_vectors(chunks):
    """Return one embedding for each chunk, in the same order as the chunks.

    Embedding the chunks is the slow part, and it only has to happen once.
    The result is saved in vectors.npz and read from there the next time.
    If the chunks or the embedding model have changed since it was saved,
    the saved embeddings are no longer usable and everything is embedded
    again.
    """
    ids = [chunk["id"] for chunk in chunks]
    if VECTORS_FILE.exists():
        saved = np.load(VECTORS_FILE)
        if str(saved["model"]) == MODEL_NAME and list(saved["ids"]) == ids:
            return saved["vectors"]
        print("The chunks or the embedding model changed, so the saved embeddings can't be used.")

    print(f"Embedding {len(chunks)} chunks with {MODEL_NAME} ...")
    started = time.time()
    vectors = embed_texts([chunk["text"] for chunk in chunks])
    np.savez(VECTORS_FILE, vectors=vectors, ids=np.array(ids), model=np.array(MODEL_NAME))
    print(f"Done in {time.time() - started:.1f} seconds: {vectors.shape[1]} numbers for each chunk, "
          f"saved in {VECTORS_FILE.name}.")
    print()
    return vectors


# ---------- The four searches ----------
# Each one returns a list of (chunk, score), best first.

def search_by_shared_words(question, chunks, k):
    """Rank chunks by how many of the question's words they contain."""
    question_words = set(question.lower().split())
    scored = []
    for chunk in chunks:
        chunk_words = set(chunk["text"].lower().split())
        scored.append((chunk, len(question_words & chunk_words)))
    scored.sort(key=lambda pair: pair[1], reverse=True)
    return scored[:k]


def nearest(question_vector, chunks, vectors, k):
    """The k chunks whose embeddings are closest to the question's embedding.

    This compares the question with every chunk, one after another. That is
    called exact search. It is fine for a few dozen chunks. A vector database
    does the same job for millions of chunks without comparing against every
    one of them.
    """
    scores = vectors @ question_vector  # one cosine similarity for each chunk
    best = np.argsort(scores)[::-1][:k]
    return [(chunks[i], float(scores[i])) for i in best]


def search_by_meaning(question, chunks, vectors, k):
    """Rank chunks by how close their embeddings are to the question's."""
    question_vector = embed_texts([question], is_question=True)[0]
    return nearest(question_vector, chunks, vectors, k)


def split_into_words(text):
    """Lower-case words and numbers. A code like V-113 stays in one piece."""
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())


def word_weight(word, chunks_as_words):
    """How much one word counts in a keyword search.

    A word found in few chunks gets a high weight. A word found in almost
    every chunk gets a weight close to 0, because it doesn't help tell the
    chunks apart.
    """
    total = len(chunks_as_words)
    with_word = sum(1 for words in chunks_as_words if word in words)
    return math.log(1 + (total - with_word + 0.5) / (with_word + 0.5))


def search_by_keyword(question, chunks, k):
    """Rank chunks by the question's words they contain, weighted by how rare each word is.

    This is the scoring method called BM25, the usual one for keyword
    search. For each of the question's words found in a chunk, the chunk
    earns that word's weight. A word that appears several times earns a
    little more, and a long chunk earns a little less, since a long chunk
    has more chances to contain any word.
    """
    chunks_as_words = [split_into_words(chunk["text"]) for chunk in chunks]
    average_length = sum(len(words) for words in chunks_as_words) / len(chunks_as_words)

    scored = []
    for chunk, words in zip(chunks, chunks_as_words):
        score = 0.0
        for word in set(split_into_words(question)):
            times = words.count(word)
            if times == 0:
                continue
            length_factor = 1 - 0.75 + 0.75 * len(words) / average_length
            score += word_weight(word, chunks_as_words) * times * 2.5 / (times + 1.5 * length_factor)
        scored.append((chunk, score))
    scored.sort(key=lambda pair: pair[1], reverse=True)
    return [(chunk, score) for chunk, score in scored[:k] if score > 0]


def merge_by_rank(lists, k):
    """Merge several ranked lists of (chunk, score) into one list of the k best.

    The scores in the lists are on different scales, so they can't be added.
    The places can. Each chunk gets 1 / (60 + its place) from every list it
    is in, and the chunks with the highest totals win. A chunk near the top
    of both lists beats a chunk at the top of only one. 60 is the usual
    number for this. It keeps first place from counting far more than
    second or third.
    """
    totals = {}
    chunks_by_id = {}
    for results in lists:
        for place, (chunk, _) in enumerate(results, start=1):
            totals[chunk["id"]] = totals.get(chunk["id"], 0) + 1 / (60 + place)
            chunks_by_id[chunk["id"]] = chunk
    best_ids = sorted(totals, key=lambda chunk_id: totals[chunk_id], reverse=True)[:k]
    return [(chunks_by_id[chunk_id], totals[chunk_id]) for chunk_id in best_ids]


def search_hybrid(question, chunks, vectors, k):
    """Search by meaning and by keyword, then merge the two lists by rank."""
    candidates = k * 3  # look further down each list than we need
    by_meaning = search_by_meaning(question, chunks, vectors, candidates)
    by_keyword = search_by_keyword(question, chunks, candidates)
    return merge_by_rank([by_meaning, by_keyword], k)


def search(question, mode, chunks, vectors, k):
    """Run one kind of search. `vectors` is only used by meaning and hybrid."""
    if mode == "shared_words":
        return search_by_shared_words(question, chunks, k)
    if mode == "meaning":
        return search_by_meaning(question, chunks, vectors, k)
    if mode == "keyword":
        return search_by_keyword(question, chunks, k)
    if mode == "hybrid":
        return search_hybrid(question, chunks, vectors, k)
    raise SystemExit(f'❌ "{mode}" is not a kind of search. Use one of: {", ".join(MODES)}')


# ---------- Printing ----------

def where(chunk):
    """Where a chunk is from, like "rules.pdf#2", or "rules.pdf#2-3" for two pages."""
    if chunk["last_page"] > chunk["page"]:
        return f'{chunk["source"]}#{chunk["page"]}-{chunk["last_page"]}'
    return f'{chunk["source"]}#{chunk["page"]}'


def one_line(text, length=70):
    text = " ".join(text.split())
    return text if len(text) <= length else text[:length - 3] + "..."


def print_word_weights(question, chunks):
    chunks_as_words = [split_into_words(chunk["text"]) for chunk in chunks]
    print("How much each word in the question counts. Rare words count for more:")
    print()
    print(f"  {'Word':<14} {'Chunks with it':<16} Weight")
    words = sorted(set(split_into_words(question)),
                   key=lambda word: word_weight(word, chunks_as_words), reverse=True)
    for word in words:
        with_word = sum(1 for chunk_words in chunks_as_words if word in chunk_words)
        count = f"{with_word} of {len(chunks)}"
        if with_word == 0:
            print(f"  {word:<14} {count:<16} not in any chunk, so it can't help")
        else:
            print(f"  {word:<14} {count:<16} {word_weight(word, chunks_as_words):.2f}")
    print()


def places_in(results):
    """Each chunk's place in a ranked list: {chunk id: 1 for first, 2 for second, ...}."""
    return {chunk["id"]: place for place, (chunk, _) in enumerate(results, start=1)}


def main():
    parser = argparse.ArgumentParser(description="Search the Larkhaven sample documents.")
    parser.add_argument("question")
    parser.add_argument("mode", nargs="?", default="meaning", choices=MODES)
    parser.add_argument("--k", type=int, default=4, help="how many results to show")
    parser.add_argument("--only", help="search only this document, like parking-permit-regulations.pdf")
    parser.add_argument("--full", action="store_true", help="print each chunk's whole text")
    args = parser.parse_args()

    chunks = load_chunks()
    vectors = load_vectors(chunks) if args.mode in ("meaning", "hybrid") else None

    if args.only:
        # Filtering: keep the chunks from one document and search only those.
        keep = [i for i, chunk in enumerate(chunks) if chunk["source"] == args.only]
        if not keep:
            sources = sorted(set(chunk["source"] for chunk in chunks))
            raise SystemExit(f'❌ No chunks come from "{args.only}". The documents are: {", ".join(sources)}')
        chunks = [chunks[i] for i in keep]
        vectors = vectors[keep] if vectors is not None else None

    if args.mode == "meaning":
        # The same two steps as search_by_meaning, timed one at a time.
        load_model()
        started = time.perf_counter()
        question_vector = embed_texts([args.question], is_question=True)[0]
        embed_seconds = time.perf_counter() - started
        started = time.perf_counter()
        results = nearest(question_vector, chunks, vectors, args.k)
        compare_seconds = time.perf_counter() - started
    else:
        results = search(args.question, args.mode, chunks, vectors, args.k)

    print(f"Question: {args.question}")
    print(f"Search:   {args.mode}, over {len(chunks)} chunks" + (f" from {args.only}" if args.only else ""))
    print()

    if args.mode == "keyword":
        print_word_weights(args.question, chunks)

    if args.mode == "hybrid":
        candidates = args.k * 3
        meaning_places = places_in(search_by_meaning(args.question, chunks, vectors, candidates))
        keyword_places = places_in(search_by_keyword(args.question, chunks, candidates))
        print(f"Each list holds its top {candidates} chunks. A dash means the chunk is not in that list.")
        print()
        print(f"{'Rank':<5} {'Total':<7} {'Meaning':<8} {'Keyword':<8} {'Where':<40} Text")
        print("-" * 120)
        for rank, (chunk, total) in enumerate(results, start=1):
            by_meaning = f'#{meaning_places[chunk["id"]]}' if chunk["id"] in meaning_places else "-"
            by_keyword = f'#{keyword_places[chunk["id"]]}' if chunk["id"] in keyword_places else "-"
            print(f"{rank:<5} {total:<7.4f} {by_meaning:<8} {by_keyword:<8} {where(chunk):<40} {one_line(chunk['text'], 50)}")
    else:
        print(f"{'Rank':<5} {'Score':<7} {'Where':<40} Text")
        print("-" * 120)
        for rank, (chunk, score) in enumerate(results, start=1):
            shown = f"{score:.3f}" if args.mode != "shared_words" else str(score)
            print(f"{rank:<5} {shown:<7} {where(chunk):<40} {one_line(chunk['text'])}")

    if args.full:
        for rank, (chunk, _) in enumerate(results, start=1):
            print()
            print(f"--- {rank}. {chunk['id']} ({where(chunk)}) ---")
            print(chunk["text"])

    if args.mode == "meaning":
        print()
        print(f"Embedding the question took {embed_seconds:.3f} seconds.")
        print(f"Comparing it with all {len(chunks)} chunks took {compare_seconds:.5f} seconds.")


if __name__ == "__main__":
    main()
