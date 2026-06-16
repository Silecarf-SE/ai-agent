from pathlib import Path
import re

from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document


DOCS_DIR = Path("docs")
INDEX_DIR = "faiss_index"

documents = []

for pdf_path in DOCS_DIR.glob("*.pdf"):
    reader = PdfReader(str(pdf_path))

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if not text:
            continue

        # PDF에서 깨져 나온 줄바꿈/공백을 정리
        text = re.sub(r"\s+", " ", text).strip()

        # 나중에 답변 출처 표시용 metadata
        documents.append(
            Document(
                page_content=text,
                metadata={
                    "source": pdf_path.name,
                    "page": page_number,
                },
            )
        )

print(f"로드한 PDF 페이지 수: {len(documents)}")

splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=150
)

chunks = splitter.split_documents(documents)

print(f"Chunk 개수: {len(chunks)}")

embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-m3"
)

vectorstore = FAISS.from_documents(
    chunks,
    embedding=embeddings
)

vectorstore.save_local(INDEX_DIR)

print("FAISS 저장 완료")