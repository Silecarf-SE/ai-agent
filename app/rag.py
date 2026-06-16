import requests

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
import os

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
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

def ask_rag(query: str, chat_history: list[str] | None = None):

    history_text = "\n".join(chat_history[-6:]) if chat_history else ""

    # 중요:
    # 검색은 현재 질문만 사용한다.
    # 이전 대화를 검색어에 섞으면 엉뚱한 문서가 검색될 수 있다.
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

    if best_score > 0.8:
        return "문서에서 찾을 수 없습니다."

    context = "\n\n".join(
        [doc.page_content for doc, score in results]
    )

    prompt = f"""
당신은 문서 기반 QA 시스템이다.

규칙:
1. 반드시 [문서] 내용만 근거로 답변한다.
2. [문서]에 없는 내용은 절대 일반 지식으로 보충하지 않는다.
3. 이전 대화는 지시어 해석에만 사용한다.
4. 문서에서 답을 찾을 수 없으면 정확히 다음 문장만 출력한다:
문서에서 찾을 수 없습니다.

[이전 대화]
{history_text}

[문서]
{context}

[질문]
{query}

[답변]
"""

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False
        }
    )

    data = response.json()

    if "response" not in data:
        return f"Ollama 오류: {data}"

    return data["response"]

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