from pypdf import PdfReader

pdf_path = "docs/Tech-infra-architecture-240524-025036.pdf"

reader = PdfReader(pdf_path)

print(f"페이지 수: {len(reader.pages)}")

for page_num, page in enumerate(reader.pages):
    text = page.extract_text()

    print("\n" + "=" * 50)
    print(f"PAGE {page_num + 1}")
    print("=" * 50)

    print(text[:1000])