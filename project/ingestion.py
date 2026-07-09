import os
import hashlib
import json
from datetime import datetime

# ==========================================
# CONFIGURATION
# ==========================================

DOCUMENT_FOLDER = "documents"

SUPPORTED_FILES = [
    ".pdf",
    ".docx",
    ".txt",
    ".png",
    ".jpg",
    ".jpeg"
]

# ==========================================
# GENERATE FILE HASH
# ==========================================

def generate_file_hash(filepath):
    md5 = hashlib.md5()

    with open(filepath, "rb") as f:
        while chunk := f.read(4096):
            md5.update(chunk)

    return md5.hexdigest()

# ==========================================
# EXTRACT METADATA
# ==========================================

def extract_metadata(filepath):

    stat = os.stat(filepath)

    metadata = {
        "file_name": os.path.basename(filepath),
        "file_path": filepath,
        "file_type": os.path.splitext(filepath)[1],
        "file_size_kb": round(stat.st_size / 1024, 2),
        "created_time": datetime.fromtimestamp(
            stat.st_ctime
        ).strftime("%Y-%m-%d %H:%M:%S"),
        "modified_time": datetime.fromtimestamp(
            stat.st_mtime
        ).strftime("%Y-%m-%d %H:%M:%S"),
        "file_hash": generate_file_hash(filepath)
    }

    return metadata

# ==========================================
# SCAN DOCUMENTS
# ==========================================

def scan_documents(folder):

    all_files = []

    for root, dirs, files in os.walk(folder):

        for file in files:

            ext = os.path.splitext(file)[1].lower()

            if ext in SUPPORTED_FILES:

                filepath = os.path.join(root, file)

                all_files.append(filepath)

    return all_files

# ==========================================
# DEDUPLICATION
# ==========================================

def remove_duplicates(files):

    unique_files = []
    hash_set = set()

    for file in files:

        file_hash = generate_file_hash(file)

        if file_hash not in hash_set:

            hash_set.add(file_hash)

            unique_files.append(file)

        else:

            print(f"Duplicate Skipped -> {file}")

    return unique_files

# ==========================================
# INGESTION PIPELINE
# ==========================================

def ingest_documents():

    print("Scanning Documents...")

    files = scan_documents(DOCUMENT_FOLDER)

    print(f"Found {len(files)} files")

    unique_files = remove_duplicates(files)

    print(f"After Deduplication: {len(unique_files)} files")

    metadata_store = []

    document_id = 1

    for file in unique_files:

        metadata = extract_metadata(file)

        metadata["document_id"] = document_id

        metadata["source"] = "Local Storage"

        metadata_store.append(metadata)

        document_id += 1

    return metadata_store

# ==========================================
# SAVE METADATA
# ==========================================

def save_metadata(metadata):

    os.makedirs("output", exist_ok=True)

    output_file = "output/document_metadata.json"

    with open(output_file, "w", encoding="utf-8") as f:

        json.dump(
            metadata,
            f,
            indent=4
        )

    print(f"\nMetadata saved to {output_file}")

# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    print("=" * 60)
    print("AI DOCUMENT READER - INGESTION PIPELINE")
    print("=" * 60)

    metadata = ingest_documents()

    save_metadata(metadata)

    print("\nDocuments Processed:\n")

    for item in metadata:

        print("--------------------------------")
        print("Document ID :", item["document_id"])
        print("File Name   :", item["file_name"])
        print("File Type   :", item["file_type"])
        print("Size (KB)   :", item["file_size_kb"])
        print("Hash        :", item["file_hash"][:12])