import fitz
from pathlib import Path

CORPUS_DIR = Path("corpus")

keywords = {
    1: [
        "attention", "attention span", "attentional control",
        "short-form video", "cognitive fatigue"
    ],
    2: [
        "memory retrieval", "memory", "neural activity",
        "neural connectivity", "recall"
    ],
    3: [
        "context switching", "fragmented learning",
        "cognitive processing", "task switching"
    ],
    4: [
        "limitations", "future research", "research gaps",
        "methodological", "causality"
    ]
}

for pdf_path in CORPUS_DIR.glob("*.pdf"):
    doc = fitz.open(pdf_path)

    print(f"\n{'=' * 60}")
    print(f"DOCUMENT: {pdf_path.name}")

    for question_id, terms in keywords.items():
        matches = []

        for page_number, page in enumerate(doc, start=1):
            text = page.get_text().lower()

            found = [term for term in terms if term.lower() in text]

            if found:
                matches.append((page_number, found))

        print(f"\nQuestion {question_id}:")
        for page_number, found in matches:
            print(f"  Page {page_number}: {', '.join(found)}")

    doc.close()