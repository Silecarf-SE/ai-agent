FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY faiss_index ./faiss_index
COPY docs ./docs

# WSL에 이미 받아둔 HuggingFace 모델 캐시를 컨테이너 안으로 복사
COPY .cache/huggingface /root/.cache/huggingface

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]