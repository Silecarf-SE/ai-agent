# 사용자의 질문을 받아서
# FAISS에서 관련 문서를 찾고
# Ollama(Llama3)에게 전달해서
# 최종 답변을 생성하는 코드

import requests

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings


# ------------------------
# 1. 임베딩 모델 로드
# ------------------------
#
# 문서를 저장할 때 사용한 임베딩 모델과
# 검색할 때 사용하는 임베딩 모델은 반드시 같아야 함.
#
# 문서 저장:
# "LocalStack은 AWS..."
# ↓
# 벡터 변환
#
# 질문:
# "LocalStack이 뭐야?"
# ↓
# 벡터 변환
#
# 같은 기준으로 변환해야
# 서로 비교 가능함.
#

embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-m3"
)


# ------------------------
# 2. 저장된 FAISS 로드
# ------------------------
#
# 이전에 만든 faiss_index 읽기
#

vectorstore = FAISS.load_local(
    "faiss_index",
    embeddings,
    allow_dangerous_deserialization=True
)


# ------------------------
# 3. 사용자 질문
# ------------------------
#
# 나중에는 FastAPI에서 받을 예정
#
chat_history = []
history_text = ""
query = input("질문:")

# ------------------------
# 4. 관련 문서 검색
# ------------------------
#
# 가장 비슷한 Chunk 3개 가져오기
#

# results = vectorstore.similarity_search(
#     query,
#     k=3
# )

results = vectorstore.similarity_search_with_score(
    query,
    k=3
)

for doc, score in results:
    print("=" * 50)
    print(score)
    print(doc.page_content[:300])

# ------------------------
# 5. 검색 결과 합치기
# ------------------------
#
# GPT나 Llama는
#
# chunk1
# chunk2
# chunk3
#
# 각각 따로 넣는 것보다
#
# 하나의 Context로 합쳐서 넣는 것이 좋음
#

context = "\n\n".join(
    [doc.page_content for doc, score in results]
)
print("\n검색 결과 점수")

for doc, score in results:
    print(score)

best_score = results[0][1]
print(f"\n최고 점수: {best_score}")

if best_score > 0.8:
    print("\n문서에서 찾을 수 없습니다.")
    exit()

# ------------------------
# 6. Prompt 작성
# ------------------------
#
# AI에게 역할 부여
#
# 중요:
# 문서에 없는 내용은 모른다고 답하게 함
#
# 이게 Hallucination 방지의 시작
#

prompt = f"""
당신은 문서 기반 QA 시스템이다.

반드시 아래 문서 내용만 사용해서 답변하라.

문서에 없는 내용은 절대 추론하지 마라.

문서에서 답을 찾을 수 없으면 반드시

'문서에서 찾을 수 없습니다.'

라고만 답변하라.

이전 대화:

{history_text}

문서:

{context}

질문:

{query}

답변:
"""


# ------------------------
# 7. Ollama 호출
# ------------------------
#
# localhost:11434
#
# 현재 ollama serve가
# 이 포트에서 실행 중
#

response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "llama3.2:3b",
        "prompt": prompt,
        "stream": False
    }
)



# ------------------------
# 8. 결과 출력
# ------------------------

answer = response.json()["response"]

print("\n질문:")
print(query)

print("\n답변:")
print(answer)

answer = response.json()["response"]

chat_history.append(f"사용자: {query}")
chat_history.append(f"AI: {answer}")
history_text = "\n".join(chat_history)