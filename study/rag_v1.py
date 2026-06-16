import requests

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
import os

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")

# ------------------------
# 1. 임베딩 모델 로드
# ------------------------

embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-m3"
)


# ------------------------
# 2. FAISS 로드
# ------------------------

vectorstore = FAISS.load_local(
    "faiss_index",
    embeddings,
    allow_dangerous_deserialization=True
)


# ------------------------
# 3. RAG 함수
# ------------------------
#
# FastAPI에서도 사용
# CLI 테스트에서도 사용
#

def ask_rag(query: str):

    results = vectorstore.similarity_search_with_score(
        query,
        k=3
    )

    print("\n검색 결과")

    for doc, score in results:
        print("=" * 50)
        print(score)
        print(doc.page_content[:300])

    best_score = results[0][1]

    print(f"\n최고 점수: {best_score}")

    # 문서에 없다고 판단

    if best_score > 0.8:
        return "문서에서 찾을 수 없습니다."

    context = "\n\n".join(
        [doc.page_content for doc, score in results]
    )

    prompt = f"""
당신은 문서 기반 QA 시스템이다.

반드시 아래 문서 내용만 사용해서 답변하라.

문서에 없는 내용은 절대 추론하지 마라.

문서에서 답을 찾을 수 없으면 반드시

'문서에서 찾을 수 없습니다.'

라고만 답변하라.

문서:

{context}

질문:

{query}

답변:
"""

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": "llama3.2:3b",
            "prompt": prompt,
            "stream": False
        }
    )
    print("Ollama status:", response.status_code)
    print("Ollama raw:", response.text)
    data = response.json()

    if "response" not in data:
        return f"Ollama 오류: {data}"

    answer = data["response"]
    return answer


# ------------------------
# 4. CLI 테스트용
# ------------------------
#
# python app/rag.py
#
# 로 실행하면 동작
#

if __name__ == "__main__":

    query = input("질문:")

    answer = ask_rag(query)

    print("\n질문:")
    print(query)

    print("\n답변:")
    print(answer)