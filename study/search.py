from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vectorstore = FAISS.load_local(
    "faiss_index",
    embeddings,
    allow_dangerous_deserialization=True
)

# query = "PVC 백업 방법 알려줘"
query = "LocalStack이 뭐야?"

results = vectorstore.similarity_search_with_score(
    query,
    k=3
)

for doc, score in results:
    print(score)
    print(doc.page_content[:200])

# for idx, doc in enumerate(results):
#     print("\n" + "=" * 50)
#     print(f"RESULT {idx+1}")
#     print("=" * 50)

#     print(doc.page_content)