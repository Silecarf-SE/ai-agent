
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
import re

pdf_path = "docs/Tech-infra-architecture-240524-025036.pdf"

reader = PdfReader(pdf_path)

full_text = ""

for page in reader.pages:
    text = page.extract_text()

    if text:

        # 여러 개의 공백을 1개로 변경
        text = re.sub(r"\s+", " ", text)

        full_text += text + "\n"

splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=150
)

chunks = splitter.split_text(full_text)

print(f"Chunk 개수: {len(chunks)}")

embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-m3"
)

vectorstore = FAISS.from_texts(
    chunks,
    embedding=embeddings
)

vectorstore.save_local("faiss_index")

print("FAISS 저장 완료")