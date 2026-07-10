import os
import json
import faiss  # used for save vector embeddings and search for similar embeddings
import numpy as np

from sentence_transformers import SentenceTransformer # used to transform text into vector embeddings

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
        chunk["chunk_text"]     # extract the chunk text from each chunk
        for chunk in chunks     # iterate over each chunk in the list of chunks
    ]

    embeddings = model.encode(
        texts,                  # encode the list of chunk texts into vector embeddings
        show_progress_bar=True  # 
    )

    return np.array(
        embeddings,             # convert the list of embeddings into a numpy array for efficient storage and computation
        dtype=np.float32
    )

# ==========================================
# CREATE VECTOR INDEX
# ==========================================

def create_faiss_index(embeddings):

    dimension = embeddings.shape[1]     # shape[1] gives the number of columns in the embeddings array, which corresponds to the dimensionality of the vector embeddings

    index = faiss.IndexFlatL2(          # create a FAISS index for efficient similarity search using L2 distance (Euclidean distance) as the metric for comparing vector embeddings
        dimension
    )

    index.add(embeddings)               # add the vector embeddings to the FAISS index for later retrieval and similarity search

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

    index = faiss.read_index(       # read the FAISS index from the specified file path and load it into memory for similarity search operations
        INDEX_FILE
    )

    with open(
        METADATA_FILE,              # read the metadata JSON file from the specified file path and load it into memory for retrieving information about the stored chunks
        "r",
        encoding="utf-8"
    ) as f:

        metadata = json.load(f)     # load the metadata from the JSON file into a Python object for later use in displaying search results and retrieving chunk information

    return index, metadata

# ==========================================
# VECTOR SEARCH
# ==========================================

def search_documents(query):

    index, metadata = load_vector_db()          # load the FAISS index and metadata from the vector database for performing similarity search operations based on the provided query

    query_embedding = model.encode([query])     # encode the input query into a vector embedding to perform similarity search against the stored chunk embeddings in the FAISS index

    query_embedding = np.array(
        query_embedding,                        # convert the query embedding into a numpy array  to ensure compatibility with the FAISS index for similarity search operations
        dtype=np.float32
    )

    distances, indices = index.search(           # search the FAISS index for the top K most similar vector embeddings to the query embedding, returning the distances and indices of the matching chunks in the metadata
        query_embedding,
        TOP_K
    )

    print("\nTop Results")
    print("=" * 50)

    for i, idx in enumerate(indices[0]):        # i maintains the rank of the result, while idx retrieves the corresponding index of the chunk in the metadata for displaying relevant information about the search results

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