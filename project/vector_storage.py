import os
import json
import faiss
import numpy as np

from sentence_transformers import SentenceTransformer

# ==========================================
# CONFIGURATION
# ==========================================

INPUT_FILE = "processed_data/processed_chunks.json"

VECTOR_DB_FOLDER = "vector_db"

INDEX_FILE = os.path.join(
    VECTOR_DB_FOLDER,
    "faiss_index.bin"
)

METADATA_FILE = os.path.join(
    VECTOR_DB_FOLDER,
    "metadata.json"
)

TOP_K = 5

# ==========================================
# LOAD EMBEDDING MODEL
# ==========================================

print("Loading embedding model...")

model = SentenceTransformer(
    "BAAI/bge-small-en-v1.5"
)

print("Embedding model loaded.")

# ==========================================
# LOAD CHUNKS
# ==========================================

def load_chunks():

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        data = json.load(f)

    return data

# ==========================================
# GENERATE EMBEDDINGS
# ==========================================

def generate_embeddings(chunks):

    texts = [
        chunk["chunk_text"]
        for chunk in chunks
    ]

    embeddings = model.encode(
        texts,
        show_progress_bar=True
    )

    return np.array(
        embeddings,
        dtype=np.float32
    )

# ==========================================
# CREATE VECTOR INDEX
# ==========================================

def create_faiss_index(embeddings):

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(
        dimension
    )

    index.add(embeddings)

    return index

# ==========================================
# SAVE VECTOR DATABASE
# ==========================================

def save_vector_db(index, metadata):

    os.makedirs(
        VECTOR_DB_FOLDER,
        exist_ok=True
    )

    faiss.write_index(
        index,
        INDEX_FILE
    )

    with open(
        METADATA_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            metadata,
            f,
            indent=4,
            ensure_ascii=False
        )

# ==========================================
# LOAD VECTOR DATABASE
# ==========================================

def load_vector_db():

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
# VECTOR SEARCH
# ==========================================

def search_documents(query):

    index, metadata = load_vector_db()

    query_embedding = model.encode(
        [query]
    )

    query_embedding = np.array(
        query_embedding,
        dtype=np.float32
    )

    distances, indices = index.search(
        query_embedding,
        TOP_K
    )

    print("\nTop Results")
    print("=" * 50)

    for i, idx in enumerate(indices[0]):

        result = metadata[idx]

        print(f"\nRank      : {i+1}")
        print(f"File Name : {result['file_name']}")
        print(f"Chunk ID  : {result['chunk_id']}")
        print(f"Distance  : {float(distances[0]):.4f}")

        print("\nText")
        print("-" * 50)

        print(
            result["chunk_text"][:300]
        )

# ==========================================
# BUILD VECTOR DATABASE
# ==========================================

def build_vector_database():

    print("\nLoading chunks...")

    chunks = load_chunks()

    print(
        f"Chunks Loaded: {len(chunks)}"
    )

    print(
        "\nGenerating embeddings..."
    )

    embeddings = generate_embeddings(
        chunks
    )

    print(
        f"Embeddings Shape: {embeddings.shape}"
    )

    print(
        "\nCreating FAISS Index..."
    )

    index = create_faiss_index(
        embeddings
    )

    print(
        f"Vectors Stored: {index.ntotal}"
    )

    save_vector_db(
        index,
        chunks
    )

    print(
        "\nVector Database Created Successfully"
    )

# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    while True:

        print("\n")
        print("=" * 60)
        print("DAY 4 - VECTOR STORAGE")
        print("=" * 60)

        print("1. Build Vector Database")
        print("2. Test Similarity Search")
        print("3. Exit")

        choice = input(
            "\nEnter Choice: "
        )

        if choice == "1":

            build_vector_database()

        elif choice == "2":

            query = input(
                "\nEnter Search Query: "
            )

            search_documents(
                query
            )

        elif choice == "3":

            break

        else:

            print(
                "Invalid Choice"
            )