import os
import fitz
import pytesseract
from PIL import Image
import io
from tqdm import tqdm
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

# Tesseract OCR path set karo
pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_PATH


def extract_text_from_pdf(pdf_path: str) -> list:
    doc = fitz.open(pdf_path)
    filename = os.path.basename(pdf_path)
    pages_data = []
    ocr_pages_count = 0

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text().strip()

        # Agar native text bahut kam hai (scanned page), OCR use karo
        if len(text) < 50:
            try:
                pix = page.get_pixmap(dpi=200)
                img_bytes = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_bytes))
                text = pytesseract.image_to_string(img)
                ocr_pages_count += 1
            except Exception as e:
                print(f"    OCR failed on page {page_num+1}: {e}")
                text = ""

        text = " ".join(text.split())
        if text:
            pages_data.append({
                "text": text,
                "filename": filename,
                "page": page_num + 1
            })

    doc.close()
    if ocr_pages_count > 0:
        print(f"    ℹ️ {ocr_pages_count} pages required OCR in {filename}")
    return pages_data


def chunk_pages(pages_data: list) -> list:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ".", " "]
    )
    chunks = []
    for page in pages_data:
        splits = splitter.split_text(page["text"])
        for i, chunk in enumerate(splits):
            chunks.append({
                "text": chunk,
                "filename": page["filename"],
                "page": page["page"],
                "chunk_id": f"{page['filename']}_p{page['page']}_c{i}"
            })
    return chunks


def build_vectorstore():
    print("Loading embedding model...")
    embeddings = HuggingFaceEmbeddings(
        model_name=config.EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"}
    )

    all_chunks = []
    pdf_files = [f for f in os.listdir(config.PDF_DIR) if f.endswith(".pdf")]

    if not pdf_files:
        print(f"No PDFs found in {config.PDF_DIR}!")
        return None

    print(f"Found {len(pdf_files)} PDFs. Processing...")

    for pdf_file in tqdm(pdf_files, desc="Ingesting PDFs"):
        pdf_path = os.path.join(config.PDF_DIR, pdf_file)
        try:
            pages = extract_text_from_pdf(pdf_path)
            chunks = chunk_pages(pages)
            all_chunks.extend(chunks)
            print(f"  ✓ {pdf_file}: {len(pages)} pages, {len(chunks)} chunks")
        except Exception as e:
            print(f"  ✗ Error: {pdf_file}: {e}")

    print(f"\nTotal chunks: {len(all_chunks)}")
    print("Building FAISS index...")

    texts = [c["text"] for c in all_chunks]
    metadatas = [{"filename": c["filename"], "page": c["page"]} for c in all_chunks]

    vectorstore = FAISS.from_texts(texts, embeddings, metadatas=metadatas)
    vectorstore.save_local(config.VECTORSTORE_DIR)
    print("Vectorstore saved successfully!")
    return vectorstore


if __name__ == "__main__":
    build_vectorstore()