from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

pdf_path = "docs/Tech-infra-architecture-240524-025036.pdf"

reader = PdfReader(pdf_path)

full_text = ""

for page in reader.pages:
    text = page.extract_text()

    if text:
        full_text += text + "\n"

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

chunks = splitter.split_text(full_text)

print(f"Chunk 개수: {len(chunks)}")

for i, chunk in enumerate(chunks):
    print("\n" + "=" * 50)
    print(f"CHUNK {i+1}")
    print("=" * 50)

    print(chunk[:300])