import re
import chromadb
import ollama
from sentence_transformers import SentenceTransformer

MODEL = "qwen3.5:4b"
N_RESULTS = 4
MAX_DISTANCE = 0.9              # tune this with your out-of-scope questions

embedder = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
collection = chromadb.PersistentClient(path="chroma_db").get_collection("docs")

SYSTEM = (
    "You answer questions about course documents. "
    "Use ONLY the context provided. If the answer is not in the context, say exactly: "
    "\"I don't know based on the documents.\" Do not use outside knowledge. "
    "Answer in the same language as the question. "
    "After the answer, mention the sources you used as (file, page)."
)


def retrieve(question, n=N_RESULTS):
    res = collection.query(query_embeddings=embedder.encode([question]).tolist(), n_results=n)
    return [
        {"text": d, "source": m["source"], "page": m["page"], "distance": dist}
        for d, m, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0])
    ]


def ask_llm(messages):
    options = {"temperature": 0.1}          # low = more faithful to the context
    try:
        response = ollama.chat(model=MODEL, messages=messages, options=options, think=False)
    except (TypeError, ollama.ResponseError):
        response = ollama.chat(model=MODEL, messages=messages, options=options)
    text = response["message"]["content"]
    # remove any visible reasoning block
    return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()


def answer(question):
    chunks = retrieve(question)
    if not chunks or chunks[0]["distance"] > MAX_DISTANCE:
        return "I don't know based on the documents.", chunks

    context = "\n\n".join(f"[{c['source']}, page {c['page']}]\n{c['text']}" for c in chunks)
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
    ]
    return ask_llm(messages), chunks


if __name__ == "__main__":
    while True:
        q = input("\nQuestion (empty to quit): ").strip()
        if not q:
            break
        text, chunks = answer(q)
        print("\n" + text)
        print("\nSources:", [(c["source"], c["page"], round(c["distance"], 2)) for c in chunks])