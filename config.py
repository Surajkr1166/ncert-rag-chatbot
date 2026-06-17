import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
PDF_DIR = "data/pdfs"
VECTORSTORE_DIR = "vectorstore"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
TOP_K = 5
LLM_MODEL = "llama-3.1-8b-instant"
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"