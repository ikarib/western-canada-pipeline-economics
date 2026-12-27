"""Page relevance plus literal support tests. Gold labels never enter ranking."""

import hashlib
import re
from pathlib import Path

import pandas as pd
import pymupdf

from .evidence import path, search


def evaluate():
    if not path.exists():
        raise FileNotFoundError("Collect the PBO report first")
    with pymupdf.open(stream=path.read_bytes(), filetype="pdf") as doc:
        pages = {i + 1: " ".join(p.get_text().split()) for i, p in enumerate(doc)}
    gold = pd.read_csv("data/metadata/questions.csv", keep_default_na=False)
    records = []
    for q in gold.itertuples():
        expected = set(map(int, str(q.pages).split(";")))
        results = search(q.question)
        if 0 in expected:
            records.append({"question": q.question, "abstain": int(not results)})
            continue
        ranks = [j for j, r in enumerate(results, 1) if r["page"] in expected]
        supported = any(
            r["page"] in expected and q.answer.lower() in r["passage"].lower()
            for r in results
        )
        number = None
        if re.fullmatch(r"[0-9.]+%?", q.answer):
            number = int(
                any(
                    r["page"] in expected
                    and q.answer in re.findall(r"\d+(?:\.\d+)?%?", r["passage"])
                    for r in results
                )
            )
        records.append(
            {
                "question": q.question,
                "recall3": int(bool(ranks)),
                "rr": 1 / min(ranks) if ranks else 0,
                "top_page": int(1 in ranks),
                "literal_support": int(supported),
                "number_in_candidates": number,
                "citation_integrity": all(
                    r["passage"] in pages[r["page"]] for r in results
                )
                if results
                else None,
            }
        )
    frame = pd.DataFrame(records)
    out = Path("outputs")
    out.mkdir(exist_ok=True)
    frame.to_csv(out / "retrieval.csv", index=False)
    print(hashlib.sha256(path.read_bytes()).hexdigest())
    print(frame.drop(columns="question").astype(float).agg(["mean", "count"]).T)


if __name__ == "__main__":
    evaluate()
