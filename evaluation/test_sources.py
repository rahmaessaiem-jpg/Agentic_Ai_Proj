
import json
import csv
import ast

RESULTS_FILE = "evaluation/results/comparison_results.json"
CSV_FILE = "evaluation/results/comparison_results.csv"

with open(RESULTS_FILE, encoding="utf-8") as file:
    results = json.load(file)


def extract_sources(value, sources):

    if isinstance(value, dict):
        for item in value.values():
            extract_sources(item, sources)

    elif isinstance(value, list):
        for item in value:
            extract_sources(item, sources)

    elif isinstance(value, str):

        try:
            parsed = ast.literal_eval(value)

            if isinstance(parsed, (dict, list)):
                extract_sources(parsed, sources)
                return

        except (ValueError, SyntaxError):
            pass

        current_source = None

        for line in value.splitlines():
            line = line.strip()

            if line.startswith("Source:"):
                current_source = line.split("Source:", 1)[1].strip()

            elif line.startswith("Page:") and current_source:

                page = line.split("Page:", 1)[1].strip()
                reference = f"{current_source} (Page {page})"

                if reference not in sources:
                    sources.append(reference)


for result in results:

    if result["system"] != "Agentic RAG":
        continue

    sources = []

    for output in result.get("tool_outputs", []):
        extract_sources(output["output"], sources)

    result["sources"] = sources

# Save JSON
with open(RESULTS_FILE, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4, ensure_ascii=False)

# Save CSV
fieldnames = list(dict.fromkeys(
    key for result in results for key in result
))

with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()

    for result in results:
        row = result.copy()

        for key, value in row.items():
            if isinstance(value, (list, dict)):
                row[key] = json.dumps(value, ensure_ascii=False)

        writer.writerow(row)

print("Sources successfully saved!")
print("JSON and CSV updated.")
