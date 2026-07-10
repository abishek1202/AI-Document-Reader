import json
import time
import faiss
import requests
import numpy as np

from sentence_transformers import SentenceTransformer


# ==========================================
# CONFIG
# ==========================================

INDEX_FILE = "vector_db/faiss_index.bin"
METADATA_FILE = "vector_db/metadata.json"

TOP_K = 5

OLLAMA_URL = "http://localhost:11434/api/generate"

# ==========================================
# LOAD EMBEDDING MODEL
# ==========================================

print("Loading Embedding Model...")

model = SentenceTransformer(
    "BAAI/bge-small-en-v1.5"
)

print("Embedding Model Loaded")


# ==========================================
# LOAD DATABASE
# ==========================================

def load_database():

    index = faiss.read_index(
        INDEX_FILE
    )

    with open(
        METADATA_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        metadata = json.load(f)

    return index, metadata


# ==========================================
# DOCUMENT RETRIEVAL
# ==========================================

def retrieve_documents(question):    # used for retrieving relevant documents based on the user's question using chunk embeddings and a FAISS index for similarity search

    index, metadata = load_database()

    query_embedding = model.encode(
        [question]
    )

    query_embedding = np.array(
        query_embedding,
        dtype=np.float32
    )

    distances, indices = index.search(
        query_embedding,
        TOP_K
    )

    context_parts = []
    sources = []

    for idx in indices:
        if idx == -1:
            continue

        item = metadata[int(idx)]

        context_parts.append(
            f"""
 SOURCE FILE: {item["file_name"]}
 CHUNK ID: {item["chunk_id"]}

 {item["chunk_text"]}
 """
        )

        sources.append({
            "file_name": item["file_name"],
            "chunk_id": item["chunk_id"]
        })

    context = "\n\n" + ("-" * 80) + "\n\n".join(context_parts)  # join the retrieved context parts into a single string with separators like "SOURCE FILE" and "CHUNK ID" for clarity, 

    score = float(distances[0][0])              # store the distance score of the most relevant chunk for later use in evaluating the quality of the retrieved context

    return context, sources, score


# ==========================================
# OLLAMA
# ==========================================

def ask_llama(prompt):

    response = requests.post(            # used to send a POST request to the OLLAMA API
        OLLAMA_URL,
        json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False,            # used to specify whether the response should be streamed or returned as a single response, set to False for this implementation
            "options": {
                "temperature": 0.2,
                "top_p": 0.9
            }
        },
        timeout=120
    )

    response.raise_for_status()

    answer = response.json()["response"]    # used for extracting the generated response from the OLLAMA API's JSON response to text format for further processing and display

    return (
        answer
        .replace("\\n", "\n")
        .replace("•", "-")
        .strip()
    )


# ==========================================
# QUERY ROUTER
# ==========================================

def route_query(question):      # used for determining whether the user's question is related to documents or general knowledge by checking for specific keywords in the question

    document_keywords = [

        "document",
        "policy",
        "agreement",
        "invoice",
        "contract",
        "project",
        "meeting",
        "leave",
        "pdf",
        "docx",
        "file",
        "uploaded",
        "requirement",
        "requirements",
        "scope",
        "notes",
        "report",
        "analysis"
    ]

    q = question.lower()

    for keyword in document_keywords:

        if keyword in q:
            return "DOCUMENT"

    return "GENERAL"


# ==========================================
# DOCUMENT RAG
# ==========================================

def document_rag(question):     # use for finally answering the user's question by retrieving relevant documents and generating a professional answer based on the retrieved context, while also providing sources for reference                     

    context, sources, score = retrieve_documents(       # context-retrieve document content, sources-retrieve source information, score-retrieve distance score for evaluating relevance
        question
    )

    prompt = f"""
You are a professional AI Document Analyst.

Your task is to answer questions ONLY using information available in the provided context.

IMPORTANT RULES:

1. Never invent information.
2. Never use outside knowledge.
3. If information is missing, respond:

   Answer not found in documents.

4. Format professionally in Markdown.

FORMAT RULES:

- Start with a heading.
- Use sections when useful.
- Use numbered lists for processes.
- Use bullet points for details.
- Highlight important concepts using **bold**.
- Keep answers concise and professional.
- Never return JSON.
- Never show raw \\n characters.

CONTEXT:
{context}

QUESTION:
{question}

PROFESSIONAL ANSWER:
"""

    answer = ask_llama(prompt)

    return answer, sources


# ==========================================
# GENERAL CHAT
# ==========================================

def general_chat(question):

    prompt = f"""
You are a professional AI Assistant.

Formatting Rules:

- Use Markdown.
- Add headings when appropriate.
- Use bullet points for clarity.
- Use numbered lists if explaining steps.
- Highlight important concepts with **bold**.
- Keep responses professional.

QUESTION:
{question}      

ANSWER:
"""

    return ask_llama(prompt)


# ==========================================
# AGENTIC RAG
# ==========================================

def agentic_rag(question):    # act as give answer to the user's question by determining the appropriate route (document retrieval or general chat) and

    start = time.time()         # measure the time taken to process the question for performance evaluation

    route = route_query(question)

    if route == "DOCUMENT":

        answer, sources = document_rag(
            question
        )

    else:

        answer = general_chat(
            question
        )

        sources = []

    execution_time = round(
        time.time() - start,
        2
    )

    return (
        answer,
        sources,
        execution_time,
        route
    )


# ==========================================
# CONSOLE TEST
# ==========================================

def run_chatbot():

    print("\n")
    print("=" * 70)
    print("AI DOCUMENT READER - AGENTIC RAG")
    print("=" * 70)

    while True:

        question = input(
            "\nAsk Question (exit to quit): "
        )

        if question.lower() == "exit":
            break

        try:

            answer, sources, timing, route = (
                agentic_rag(question)
            )

            print("\n")
            print("=" * 70)
            print("ROUTE")
            print("=" * 70)

            print(route)

            print("\n")
            print("=" * 70)
            print("ANSWER")
            print("=" * 70)

            print(answer)

            if sources:

                print("\n")
                print("=" * 70)
                print("SOURCES")
                print("=" * 70)

                shown = set()

                for src in sources:

                    key = (
                        src["file_name"],
                        src["chunk_id"]
                    )

                    if key not in shown:

                        shown.add(key)

                        print(
                            f"File: {src['file_name']} | "
                            f"Chunk: {src['chunk_id']}"
                        )

            print("\n")
            print("=" * 70)
            print("RESPONSE TIME")
            print("=" * 70)

            print(f"{timing} Seconds")

        except Exception as e:

            print("\nERROR")
            print(e)


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    run_chatbot()