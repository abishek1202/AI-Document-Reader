import os
import hashlib # generated file hash for deduplication
import json
from datetime import datetime

# ==========================================
# CONFIGURATION
# ==========================================

DOCUMENT_FOLDER = "documents" #location of documents to be ingested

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
    md5 = hashlib.md5()     # Generate MD5 hash for deduplication, md5 means message digest algorithm 5

    with open(filepath, "rb") as f:     
        while chunk := f.read(4096):    #read 4096 bytes batch batch ah at a time to avoid memory issues with large files
            md5.update(chunk)           #read the file in chunks and update the hash object with each chunk

    return md5.hexdigest()              #return the hexadecimal representation of the hash

# ==========================================
# EXTRACT METADATA
# ==========================================

def extract_metadata(filepath):

    stat = os.stat(filepath)                            #stat means status, it retrieves the file's metadata such as size, creation time, and modification time

    metadata = {
        "file_name": os.path.basename(filepath),
        "file_path": filepath,
        "file_type": os.path.splitext(filepath)[1],     #splitext means split extension, like pdf, docx, txt, png, jpg, jpeg
        "file_size_kb": round(stat.st_size / 1024, 2),  #round the file size to 2 decimal places bytes to kilobytes, st_size means size of the file in bytes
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

def scan_documents(folder):                         # folder is the location of documents to be ingested

    all_files = []

    for root, dirs, files in os.walk(folder):       #root means the current directory, dirs means the subdirectories, files means the files in the current directory

        for file in files:

            ext = os.path.splitext(file)[1].lower() #splitext means split extension into lowercase, like pdf, docx, txt, png, jpg, jpeg

            if ext in SUPPORTED_FILES:              #check if the file extension is in the list of supported files

                filepath = os.path.join(root, file) #join means join the root and file name to get the full path of the file  like documents/file1.pdf

                all_files.append(filepath)          #  add the file path to the list of all files

    return all_files

# ==========================================
# DEDUPLICATION
# ==========================================

def remove_duplicates(files):


    unique_files = []                           #remove duplicates from the list of files by generating a hash for each file and checking if it already exists in the hash set
    hash_set = set()                            #store the unique file hashes in a set for fast lookup

    for file in files:

        file_hash = generate_file_hash(file)    #unique hash for each file is generated, if same file is found, it does not add hash value , it gets same hash value, so it is skipped

        if file_hash not in hash_set:           #check if the file hash is not already in the hash set, if not, add it to the unique files list and add the hash to the hash set

            hash_set.add(file_hash)             #add the file hash to the hash set

            unique_files.append(file)           #add the file path to the list of unique files

        else:

            print(f"Duplicate Skipped -> {file}") 

    return unique_files

# ==========================================
# INGESTION PIPELINE
# ==========================================

def ingest_documents():

    print("Scanning Documents...")

    files = scan_documents(DOCUMENT_FOLDER)         #scan the document folder and return a list of all files with supported extensions

    print(f"Found {len(files)} files")              #print the number of files found like 10 files found

    unique_files = remove_duplicates(files)         #remove duplicates from the list of files and return a list of unique files

    print(f"After Deduplication: {len(unique_files)} files") #print the number of unique files after deduplication like 8 files after deduplication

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