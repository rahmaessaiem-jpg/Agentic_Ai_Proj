
import sys
import time
import json
import statistics
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from retrieval import retrieve_top_k_chunks

QUESTIONS_FILE = BASE_DIR / "evaluation" / "questions.json"
RESULTS_DIR = BASE_DIR / "evaluation" / "results"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)

with open(QUESTIONS_FILE, encoding="utf-8") as file:
    questions = json.load(file)

questions = [
    q for q in questions
    if q["category"] == "documents"
]

results = []

# Warm-up: exclude initial model overhead
retrieve_top_k_chunks(questions[0]["question"])

for item in questions:

    question = item["question"]
    times = []

    for _ in range(3):
        start = time.perf_counter()
        chunks = retrieve_top_k_chunks(question)
        times.append(time.perf_counter() - start)

    results.append({
        "question_id": item["id"],
        "question": question,
        "average_retrieval_time": round(statistics.mean(times), 4),
        "retrieved_chunks": len(chunks),
        "similarity_scores": [
            round(chunk["score"], 4) for chunk in chunks
        ],
        "sources": list(set(
            chunk.get("source", "Unknown")
            for chunk in chunks
        ))
    })

output_path = RESULTS_DIR / "retrieval_benchmark.json"

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4, ensure_ascii=False)

print("\nRetrieval benchmark completed.")
print(f"Results saved to: {output_path}")

for result in results:
    print(
        f"Q{result['question_id']}: "
        f"{result['average_retrieval_time']} seconds | "
        f"{result['retrieved_chunks']} chunks"
    )
