
import json
import csv
from pathlib import Path

QUESTIONS_FILE = Path("evaluation/questions.json")
OUTPUT_FILE = Path("evaluation/scoring_template.csv")

# Load evaluation questions
with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
    questions = json.load(file)

criteria = [
    "accuracy",
    "relevance",
    "completeness",
    "grounding",
    "scientific_caution"
]

rows = []

for question in questions:
    if question["category"] != "documents":
        continue

    for system in ["Classical RAG", "Agentic RAG"]:
        rows.append({
            "question_id": question["id"],
            "question": question["question"],
            "system": system,
            "accuracy": "",
            "relevance": "",
            "completeness": "",
            "grounding": "",
            "scientific_caution": "",
            "total_score": "",
            "comments": ""
        })

# Create CSV template
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"Scoring template created: {OUTPUT_FILE}")
print("Complete the scores manually after obtaining valid answers.")
