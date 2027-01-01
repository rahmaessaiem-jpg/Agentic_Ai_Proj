
import sys
import asyncio
import csv
import json
import time
import ast
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from langchain_core.messages import HumanMessage
from retrieval import retrieve_top_k_chunks
from generation import generate_rag_answer
from agent.graph import graph


# ==========================================
# PATHS
# ==========================================

QUESTIONS_FILE = BASE_DIR / "evaluation" / "questions.json"
RESULTS_DIR = BASE_DIR / "evaluation" / "results"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# TOKEN USAGE
# ==========================================

def get_token_usage(messages):
    input_tokens = 0
    output_tokens = 0
    llm_calls = 0

    for message in messages:
        if getattr(message, "type", "") != "ai":
            continue

        llm_calls += 1

        usage = getattr(message, "usage_metadata", None) or {}

        input_tokens += usage.get("input_tokens", 0)
        output_tokens += usage.get("output_tokens", 0)

    return input_tokens, output_tokens, llm_calls


# ==========================================
# CLASSICAL RAG
# ==========================================

def run_classical(question):

    start = time.perf_counter()

    chunks = retrieve_top_k_chunks(question)

    answer, sources, usage = generate_rag_answer(
        question,
        chunks,
        return_usage=True
    )

    execution_time = time.perf_counter() - start

    return {
        "answer": answer,
        "execution_time": round(execution_time, 3),
        "input_tokens": usage["input_tokens"],
        "output_tokens": usage["output_tokens"],
        "llm_calls": 1 if chunks else 0,
        "tools": "document_retrieval",
        "sources": sources,
        "tool_outputs": []
    }


# ==========================================
# AGENTIC RAG
# ==========================================

async def run_agentic(question, question_id):

    start = time.perf_counter()

    # Unique thread ID: prevents previous benchmark state
    # from influencing this execution.
    thread_id = f"evaluation_{question_id}_{time.time_ns()}"

    result = await graph.ainvoke(
        {
            "messages": [
                HumanMessage(
                    content=(
                        question
                        + "\n\nFor this evaluation, use ONLY "
                        "the document retrieval tool. Do not use "
                        "SQL or Web search."
                    )
                )
            ],
            "reflection_count": 0,
            "reflection_status": "",
            "verification_feedback": ""
        },
        config={
            "configurable": {
                "thread_id": thread_id
            }
        }
    )

    execution_time = time.perf_counter() - start
    messages = result["messages"]

    # Final answer
    final_answer = ""

    for message in reversed(messages):
        if (
            getattr(message, "type", "") == "ai"
            and not getattr(message, "tool_calls", None)
            and message.content
        ):
            final_answer = message.content
            break

    # Token usage
    input_tokens, output_tokens, llm_calls = get_token_usage(messages)

    # Tool executions
    executed_tools = []
    tool_outputs = []

    for message in messages:
        if getattr(message, "type", "") == "tool":

            executed_tools.append(message.name)

            tool_outputs.append({
                "tool": message.name,
                "output": str(message.content)
            })

    # Source extraction
    
    # Extract document references from MCP tool outputs
    sources = []

    def extract_sources(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if key.lower() == "text":
                    extract_sources(item)
                else:
                    extract_sources(item)

        elif isinstance(value, list):
            for item in value:
                extract_sources(item)

        elif isinstance(value, str):
            # MCP sometimes serializes its content as a Python list string
            try:
                parsed = ast.literal_eval(value)
                if isinstance(parsed, (dict, list)):
                    extract_sources(parsed)
                    return
            except (ValueError, SyntaxError):
                pass

            lines = value.splitlines()

            current_source = None
            current_page = None

            for line in lines:
                line = line.strip()

                if line.startswith("Source:"):
                    current_source = line.split("Source:", 1)[1].strip()

                elif line.startswith("Page:"):
                    current_page = line.split("Page:", 1)[1].strip()

                    if current_source:
                        reference = f"{current_source} (Page {current_page})"

                        if reference not in sources:
                            sources.append(reference)

    for output in tool_outputs:
        extract_sources(output["output"])

    return {
        "answer": final_answer,
        "execution_time": round(execution_time, 3),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "llm_calls": llm_calls,
        "tools": ", ".join(executed_tools),
        "sources": sources,
        "tool_outputs": tool_outputs,
        "reflection_status": result.get("reflection_status", ""),
        "reflection_count": result.get("reflection_count", 0)
    }  


# ==========================================
# SAVE RESULTS
# ==========================================

def save_results(results):

    json_path = RESULTS_DIR / "comparison_results.json"
    csv_path = RESULTS_DIR / "comparison_results.csv"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    if results:

        fieldnames = list(dict.fromkeys(
            key for result in results for key in result
        ))

        with open(csv_path, "w", newline="", encoding="utf-8") as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()

            for result in results:
                row = result.copy()

                # Store lists/dictionaries as JSON strings in CSV
                for key, value in row.items():
                    if isinstance(value, (list, dict)):
                        row[key] = json.dumps(
                            value,
                            ensure_ascii=False
                        )

                writer.writerow(row)


# ==========================================
# MAIN EVALUATION
# ==========================================

async def main():

    with open(QUESTIONS_FILE, encoding="utf-8") as file:
        questions = json.load(file)

    questions = [
        q for q in questions
        if q["category"] == "documents"
    ]

    json_path = RESULTS_DIR / "comparison_results.json"

    # Load previous results
    if json_path.exists():

        with open(json_path, encoding="utf-8") as file:
            previous_results = json.load(file)

    else:
        previous_results = []

    # Preserve previous Classical RAG results.
    # Remove old Agentic RAG results so they can be replaced.
    results_map = {}

    for result in previous_results:

        key = (
            result["question_id"],
            result["system"]
        )

        if result["system"] == "Classical RAG":
            results_map[key] = result

    # Run evaluation
    for item in questions:

        question_id = item["id"]
        question = item["question"]

        print(f"\nQuestion {question_id}: {question}")

        classical_key = (question_id, "Classical RAG")

        # Keep existing successful Classical RAG result
        if (
            classical_key in results_map
            and results_map[classical_key]["status"] == "SUCCESS"
        ):

            print("Classical RAG: Existing result preserved.")

        else:

            print("\nRunning Classical RAG...")

            try:

                result = run_classical(question)
                result["status"] = "SUCCESS"

            except Exception as error:

                result = {
                    "answer": "",
                    "execution_time": None,
                    "input_tokens": None,
                    "output_tokens": None,
                    "llm_calls": None,
                    "tools": "",
                    "sources": [],
                    "tool_outputs": [],
                    "status": "FAILED",
                    "error": str(error)
                }

                print("Classical RAG failed:", error)

            results_map[classical_key] = {
                "question_id": question_id,
                "question": question,
                "system": "Classical RAG",
                **result
            }

            save_results(list(results_map.values()))

        # ALWAYS rerun Agentic RAG
        agentic_key = (question_id, "Agentic RAG")

        print("\nRerunning Agentic RAG...")

        try:

            result = await run_agentic(question, question_id)
            result["status"] = "SUCCESS"

        except Exception as error:

            result = {
                "answer": "",
                "execution_time": None,
                "input_tokens": None,
                "output_tokens": None,
                "llm_calls": None,
                "tools": "",
                "sources": [],
                "tool_outputs": [],
                "reflection_status": "",
                "reflection_count": 0,
                "status": "FAILED",
                "error": str(error)
            }

            print("Agentic RAG failed:", error)

        results_map[agentic_key] = {
            "question_id": question_id,
            "question": question,
            "system": "Agentic RAG",
            **result
        }

        # Save after every question
        save_results(list(results_map.values()))

    print("\n================================")
    print("EVALUATION COMPLETED")
    print("================================")
    print(f"Results saved in: {RESULTS_DIR}")


if __name__ == "__main__":
    asyncio.run(main())
