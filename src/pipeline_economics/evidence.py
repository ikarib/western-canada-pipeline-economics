"""Local extractive retrieval. Only the allowlisted public report is indexed."""

import re
from pathlib import Path

import numpy as np
import pymupdf
import requests
from rank_bm25 import BM25Okapi

url = "https://distribution-a617274656661637473.pbo-dpb.ca/03a27244859717cd6e460f3bf5eb3612d9f3190b28f269c63a9bfb61aa7b23f7"
path = Path("data/raw/pbo2024.bin")


def collect():
    path.parent.mkdir(exist_ok=True, parents=True)
    r = requests.get(url, timeout=45)
    r.raise_for_status()
    if not r.content.startswith(b"%PDF"):
        raise ValueError("Unexpected report")
    path.write_bytes(r.content)


def search(query):
    if not path.exists():
        return []
    with pymupdf.open(stream=path.read_bytes(), filetype="pdf") as doc:
        chunks = [
            (i + 1, " ".join(b[4].split()))
            for i, page in enumerate(doc)
            for b in page.get_text("blocks")
            if len(b[4]) > 25
        ]

    def words(s):
        return re.findall(r"[a-z0-9]+", s.lower())

    terms = set(words(query)) - {
        "the",
        "how",
        "did",
        "was",
        "are",
        "a",
        "for",
        "of",
        "what",
        "were",
        "in",
        "on",
        "and",
        "to",
        "is",
    }
    terms -= {
        "which",
        "who",
        "when",
        "where",
        "does",
        "assumed",
        "used",
        "how",
        "long",
        "many",
        "earlier",
        "did",
        "was",
        "year",
        "the",
    }
    tokens = [words(s) for i, s in chunks]
    score = BM25Okapi(tokens).get_scores(sorted(terms))
    return [
        {
            "title": "PBO | Trans Mountain Pipeline – 2024 Report",
            "publication": "2024-11-08",
            "page": chunks[i][0],
            "source": url,
            "passage": chunks[i][1],
            "limitation": "Historical assessment only. Verify subsequent orders.",
        }
        for i in np.argsort(-score)
        if score[i] > 0
        and len(terms.intersection(tokens[i])) >= max(2, len(terms) * 0.6)
    ][:3]
