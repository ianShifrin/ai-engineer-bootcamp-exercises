# Session 9: Vector Search, Hybrid Retrieval & Reranking

Two short scripts used in class. They search the three Larkhaven sample
documents and score how well each search did.

## Setup

Install what the scripts need:

    pip install fastembed numpy

Run every command below from inside the `session-09` folder.

## 1. Search the documents four ways

    python search.py "How long do I have to fight a parking ticket?" shared_words
    python search.py "How long do I have to fight a parking ticket?" meaning
    python search.py "How long do I have to fight a parking ticket?" keyword
    python search.py "How long do I have to fight a parking ticket?" hybrid

The first `meaning` or `hybrid` search downloads the embedding model and
embeds every chunk, which takes a minute or two. The embeddings are saved
in a file named `vectors.npz`, so later searches start right away.

Add these at the end of any search:

    --k 8                                   show 8 results (4 if you leave it off)
    --only parking-permit-regulations.pdf   search one document only
    --full                                  print each chunk's whole text

For example:

    python search.py "Which streets are in permit zone Z4?" meaning --k 2 --full

## 2. Score a search with precision and recall

    python score.py shared_words
    python score.py meaning
    python score.py keyword
    python score.py hybrid

To compare all four in one table:

    python score.py all

To change how many chunks the search returns for each question:

    python score.py meaning --k 8

## The files

- `chunks.json` holds the three sample documents, cut every 500 characters.
  This is how the Project 2 starter cuts them before you improve it, so
  many chunks start or end in the middle of a sentence. Each chunk records
  its file and its page.
- `questions.csv` holds 18 test questions. The `sources` column says where
  each answer is found, as a file and a page. Three questions have no
  sources, because the documents can't answer them.
- These are the same documents and questions that come with the Project 2
  starter. The PDFs are in the starter's `sample_documents` folder.

To try a different embedding model, change `MODEL_NAME` at the top of
`search.py`. The script notices the change and embeds every chunk again,
because embeddings from two different models can't be compared.
