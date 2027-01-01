from groq import Groq
import config

def build_augmented_prompt(query: str, retrieved_chunks: list) -> str:
    context_str = ""
    for idx, chunk in enumerate(retrieved_chunks, 1):
        context_str += f"\n[Passage {idx} - Source: {chunk['source']}, Page: {chunk['page']}]\n{chunk['content']}\n"

    prompt = f"""You are a scientific documentation assistant. Answer the user's question using ONLY the provided context passages below.
If the provided context does not contain enough information to answer the question, state strictly: "L'information demandée n'est pas présente dans le corpus."

CONTEXT:
{context_str}

QUESTION:
{query}

INSTRUCTIONS:
- Ground your response strictly in the provided passages.
- Cite the exact source document and page number for your claims.
"""
    return prompt

def generate_rag_answer(query: str, retrieved_chunks: list, return_usage=False):
    if not retrieved_chunks:
        answer = "L'information demandée n'est pas présente dans le corpus."
        if return_usage:
            return answer, [], {"input_tokens": 0, "output_tokens": 0}
        return answer, []

    prompt = build_augmented_prompt(query, retrieved_chunks)
    client = Groq(api_key=config.GROQ_API_KEY)

    response = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model=config.LLM_MODEL,
        temperature=0.0
    )

    answer_text = response.choices[0].message.content
    sources = list(set(
        f"{c['source']} (Page {c['page']})"
        for c in retrieved_chunks
    ))

    if return_usage:
        usage = {
            "input_tokens": response.usage.prompt_tokens,
            "output_tokens": response.usage.completion_tokens
        }
        return answer_text, sources, usage

    return answer_text, sources