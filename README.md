AI DOCUMENT READER

Day 1:Requirement Analysis & Data Source
Objective
Build an AI-powered Document Reader using RAG architecture to answer questions from uploaded documents. The objective of this project is to build an AI-powered Document Reader capable of understanding, indexing, and answering questions from uploaded documents using Retrieval-Augmented Generation (RAG).
The system will:
•	Read multiple document formats
•	Extract text content
•	Perform OCR on scanned documents
•	Generate vector embeddings
•	Store embeddings in FAISS
•	Retrieve relevant information
•	Generate answers using Llama3
•	Provide source references

Supported Formats
•	PDF
•	DOCX
•	TXT
•	PNG
•	JPG
•	JPEG
•	Scanned Documents

Document Processing

•	Validate uploaded files
•	Remove duplicate documents
•	Extract text content
•	Perform OCR on image-based documents
•	Clean extracted text
•	Split text into chunks
•	Generate embeddings
•	Store vectors in FAISS

Data Sources
•	Primary:
-	Local File System

•	Future:
-	SharePoint
-	Azure Blob Storage
-	Amazon S3
•	100% free local deployment
-	Ollama
-	Llama3
-	FAISS
-	Sentence Transformers
-	Tesseract OCR


Metadata Schema
{
"document_id": "DOC001",
"file_name": "HR_Policy.pdf",
"file_path": "documents/HR_Policy.pdf",
"file_type": ".pdf",
"source": "Local Storage",
"file_hash": "MD5_HASH",
"created_date": "2026-07-09",
"modified_date": "2026-07-09",
"chunk_id": 1,
"page_number": 1       }
Chunk Metadata Schema
{
"document_id": "DOC001",
"chunk_id": 5,
"chunk_text": "Employees are entitled to 20 days annual leave...",
"embedding_status": "Generated",
"source_file": "HR_Policy.pdf"
}
Ingestion Strategy
Document Upload
↓
Validation
↓
Deduplication
↓
Text Extraction
↓
OCR (if Image)
↓
Cleaning
↓
Chunking
↓
Embedding
↓
FAISS Storage







Architecture
Documents
↓
Ingestion
↓
OCR/Text Extraction
↓
Chunking
↓
Embeddings
↓
FAISS
↓
Agentic RAG
↓
Llama3
↓
Answer


Technology Stack

Layer	Technology
Programming	Python
OCR	Tesseract OCR
Text Extraction	pdfplumber, python-docx
Embeddings	BAAI/bge-small-en-v1.5
Vector Database	FAISS
LLM	Llama3
Runtime	Ollama
UI	Streamlit
Metadata Storage	JSON
Retrieval	Agentic RAG


Process workflow
DAY 1
================================

Requirement Analysis
↓
Metadata Design
↓
Architecture Design


DAY 2
================================

documents/
↓
Validation
↓
Deduplication
↓
Metadata Extraction
↓
document_metadata.json


DAY 3
================================

documents/
↓
PDF Extraction
DOCX Extraction
TXT Extraction
OCR Extraction
↓
Cleaning
↓
Chunking
↓
processed_chunks.json


DAY 4
================================

processed_chunks.json
↓
Embeddings Generated
↓
FAISS Index Created
↓
vector_db/

├── faiss_index.bin
└── metadata.json


DAY 5
================================

User Question
↓
Agent Router
↓
Embedding Model
↓
FAISS Vector Search
↓
Top-K Chunks
↓
Context Creation
↓
Llama3 (Ollama)
↓
Final Answer
↓
Source References
First-Time Full Run
# Activate venv
venv\Scripts\activate

# Install packages
pip install -r requirements.txt

# Start Ollama
ollama run llama3

# New terminal
python ingestion.py
python text_preprocessing.py
python vector_storage.py
python agentic_rag.py

streamlit run app.py





Final Project Folder Structure
project/

├── documents/
│ ├── HR_Policy.pdf
│ ├── Project_Requirements.docx
│ ├── Meeting_Notes.txt
│ ├── Invoice.jpg
│ └── Scanned_Agreement.png
│
├── output/
│ └── document_metadata.json
│
├── processed_data/
│ └── processed_chunks.json
│
├── vector_db/
│ ├── faiss_index.bin
│ └── metadata.json
│
├── ingestion.py
├── text_preprocessing.py
├── vector_storage.py
├── rag_chat.py
├── app.py
└── requirements.txt

