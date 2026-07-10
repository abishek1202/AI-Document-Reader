import os
import json
import pdfplumber
import pytesseract  # type: ignore[import]

from PIL import Image
from docx import Document

# ==========================================
# CONFIGURATION
# ==========================================

DOCUMENT_FOLDER = "documents"
OUTPUT_FOLDER = "processed_data"

SUPPORTED_FILES = [
    ".pdf",
    ".docx",
    ".txt",
    ".png",
    ".jpg",
    ".jpeg"
]

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# For Windows (Uncomment if required)
# pytesseract.pytesseract.tesseract_cmd = \
# r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ==========================================
# PDF EXTRACTION
# ==========================================

def extract_pdf(path):

    text = ""

    try:
        with pdfplumber.open(path) as pdf:                  #pdfplumber is used to open the PDF file

            for page_num, page in enumerate(pdf.pages):     #enumerate is used to loop through each page of the PDF file

                page_text = page.extract_text()

                if page_text:                               # Check if text is found on the page
                    text += page_text + "\n"                # Append the text from the page with a newline

    except Exception as e:
        print(f"PDF Error: {e}")

    return text

# ==========================================
# DOCX EXTRACTION
# ==========================================

def extract_docx(path):

    try:

        doc = Document(path)

        return "\n".join(               # Join all paragraph texts with a newline
            para.text                   # Extract text from each paragraph
            for para in doc.paragraphs  # checking each paragraph in the document
        )        
        {
          "reportMissingTypeStubs": "none"
        }

    except Exception as e:

        print(f"DOCX Error: {e}")

        return ""

# ==========================================
# TXT EXTRACTION
# ==========================================

def extract_txt(path):

    try:

        with open(path, "r", encoding="utf-8") as f:

            return f.read()

    except Exception as e:

        print(f"TXT Error: {e}")

        return ""

# ==========================================
# OCR IMAGE EXTRACTION
# ==========================================

def extract_image(path):

    try:

        image = Image.open(path)

        text = pytesseract.image_to_string(image)

        return text

    except Exception as e:

        print(f"OCR Error: {e}")

        return ""

# ==========================================
# FILE ROUTER
# ==========================================

def extract_text(filepath):

    extension = os.path.splitext(
        filepath
    )[1].lower()

    if extension == ".pdf":

        return extract_pdf(filepath)

    elif extension == ".docx":

        return extract_docx(filepath)

    elif extension == ".txt":

        return extract_txt(filepath)

    elif extension in [".png", ".jpg", ".jpeg"]:

        return extract_image(filepath)

    return ""

# ==========================================
# TEXT CLEANING
# ==========================================

def clean_text(text):

    text = text.replace("\n", " ") # replace newlines with spaces

    text = text.replace("\t", " ") # replace tabs with spaces

    text = " ".join(text.split())  # remove extra spaces

    return text.strip()            # final output with no newlines, tabs, or extra spaces

# ==========================================
# TEXT CHUNKING
# ==========================================

def chunk_text(
        text,
        chunk_size=CHUNK_SIZE,
        overlap=CHUNK_OVERLAP):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size        # 500 is the chunk size, so we take 500 characters from the start index

        chunk = text[start:end]         # Extract the chunk of text from the start index to the end index like 0 to 500, 450 to 950, etc.

        chunks.append(chunk)            # Add the chunk to the list of chunks

        start = end - overlap           # Move the start index to the end index minus the overlap (50) to create overlapping chunks

    return chunks

# ==========================================
# PROCESS DOCUMENTS
# ==========================================

def process_documents():

    processed_chunks = []

    doc_id = 1

    for root, dirs, files in os.walk(
            DOCUMENT_FOLDER):

        for file in files:

            ext = os.path.splitext(
                file
            )[1].lower()

            if ext not in SUPPORTED_FILES:
                continue

            filepath = os.path.join(
                root,
                file
            )

            print(f"\nProcessing: {file}")

            text = extract_text(filepath)

            if not text:
                print("No Text Found")
                continue

            cleaned_text = clean_text(text)

            chunks = chunk_text(
                cleaned_text
            )

            for chunk_id, chunk in enumerate(chunks):

                processed_chunks.append({

                    "document_id": doc_id,

                    "chunk_id": chunk_id,

                    "file_name": file,

                    "file_path": filepath,

                    "file_type": ext,

                    "chunk_text": chunk

                })
 
            print(
                f"Chunks Created: {len(chunks)}"
            )

            doc_id += 1

    return processed_chunks

# ==========================================
# SAVE OUTPUT
# ==========================================

def save_processed_data(data):

    os.makedirs(
        OUTPUT_FOLDER,
        exist_ok=True
    )

    output_file = os.path.join(
        OUTPUT_FOLDER,
        "processed_chunks.json"
    )

    with open(
            output_file,
            "w",
            encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )

    print(
        f"\nProcessed data saved: {output_file}"
    )

# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    print("=" * 60)
    print("DAY 3 - TEXT EXTRACTION & PREPROCESSING")
    print("=" * 60)

    processed_data = process_documents()

    save_processed_data(processed_data)

    print(
        f"\nTotal Chunks Created: {len(processed_data)}"
    )