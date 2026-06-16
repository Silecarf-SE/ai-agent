# AI-Agent RAG with Ollama + K3s

문서 기반 RAG(Retrieval Augmented Generation) 시스템

구성 요소

* FastAPI
* FAISS
* HuggingFace Embedding (BAAI/bge-m3)
* Ollama
* Llama3.2:3b
* K3s
* Traefik Ingress(K3s 내장)
* Registry:2

---

# Architecture

```text
PDF Documents
        │
        ▼
FAISS Vector Store
        │
        ▼
FastAPI RAG Server
        │
        ▼
Ollama
        │
        ▼
Llama3.2:3b
```

Kubernetes 구성

```text
Ingress
   │
   ▼
ai-agent-service
   │
   ▼
ai-agent Pod
   │
   ▼
ollama-service
   │
   ▼
ollama Pod
```

---

# Project Structure

```text
.
├── app
│   ├── main.py
│   ├── rag.py
│   └── faiss_store.py
│
├── docs
│   └── *.pdf
│
├── faiss_index
│
├── k8s
│   ├── ai-agent.yaml
│   ├── ai-agent-ingress.yaml
│   ├── ollama.yaml
│   ├── ollama-model-job.yaml
│   └── registry.yaml
│
├── requirements.txt
├── Dockerfile
└── README.md
```

---

# Local Development

## Python Environment

```bash
python3 -m venv venv

source venv/bin/activate

pip install -r requirements.txt
```

---

# Build Vector Store

PDF 파일을 docs 폴더에 저장

```text
docs/
 ├── document1.pdf
 ├── document2.pdf
 └── document3.pdf
```

FAISS 생성

```bash
python app/faiss_store.py
```

생성 결과

```text
faiss_index/
```

---

# Run Locally

## Ollama

```bash
ollama serve
```

모델 다운로드

```bash
ollama pull llama3.2:3b
```

---

## FastAPI

```bash
uvicorn app.main:app --reload
```

테스트

```bash
curl http://localhost:8000
```

---

# Docker Build

이미지 생성

```bash
sudo docker build -t ai-agent:0.1 .
```

확인

```bash
sudo docker images
```

---

# Registry Push

## Registry 확인

```bash
curl http://localhost:30500/v2/_catalog
```

---

## Tag

```bash
sudo docker tag ai-agent:0.1 \
localhost:30500/ai-agent:0.1
```

---

## Push

```bash
sudo docker push \
localhost:30500/ai-agent:0.1
```

---

## Registry 확인

```bash
curl http://localhost:30500/v2/_catalog
```

예시

```json
{
  "repositories": [
    "ai-agent"
  ]
}
```

---

# Kubernetes Deploy

## Registry

```bash
sudo kubectl apply -f k8s/registry.yaml
```

---

## Ollama

```bash
sudo kubectl apply -f k8s/ollama.yaml
```

---

## Model Pull Job

```bash
sudo kubectl apply -f k8s/ollama-model-job.yaml
```

---

## AI Agent

```bash
sudo kubectl apply -f k8s/ai-agent.yaml
```

---

## Ingress

```bash
sudo kubectl apply -f k8s/ai-agent-ingress.yaml
```

---

# Check Resources

```bash
sudo kubectl get pods
```

```bash
sudo kubectl get svc
```

```bash
sudo kubectl get ingress
```

---

# Usage

## Root

```bash
curl http://ai-agent.local
```

결과

```json
{
  "message":"RAG Server Running"
}
```

---

## Chat

```bash
curl -X POST \
http://ai-agent.local/chat \
-H "Content-Type: application/json" \
-d '{"question":"LocalStack이 뭐야?"}'
```

예시 결과

```json
{
  "question":"LocalStack이 뭐야?",
  "answer":"LocalStack은 AWS 클라우드 환경을 로컬 개발 기계에서 시뮬레이션하기 위한 도구이다."
}
```

---

# Add New PDF

새 문서 추가

```text
docs/
 ├── old.pdf
 ├── new.pdf
```

FAISS 재생성

```bash
python app/faiss_store.py
```

이미지 재빌드

```bash
sudo docker build -t ai-agent:0.2 .
```

Push

```bash
sudo docker tag ai-agent:0.2 localhost:30500/ai-agent:0.2

sudo docker push localhost:30500/ai-agent:0.2
```

Deployment 업데이트

```bash
sudo kubectl set image deployment/ai-agent \
ai-agent=localhost:30500/ai-agent:0.2
```

확인

```bash
sudo kubectl rollout status deployment/ai-agent
```

---

# Version Upgrade Workflow

## 1. 코드 수정

```bash
vim app/rag.py
```

---

## 2. 이미지 생성

```bash
sudo docker build -t ai-agent:0.7 .
```

---

## 3. Registry Push

```bash
sudo docker tag ai-agent:0.7 localhost:30500/ai-agent:0.7

sudo docker push localhost:30500/ai-agent:0.7
```

---

## 4. Deployment 변경
```bash
sudo kubectl apply -f k8s/ai-agent.yaml
```

---

## 5. 확인

```bash
sudo kubectl rollout status deployment/ai-agent
```

```bash
sudo kubectl get pods
```

```bash
curl -X POST http://ai-agent.local/chat -H "Content-Type: application/json" -d '{"question":"LocalStack이 뭐야?"}'
curl -X POST http://ai-agent.local/chat -H "Content-Type: application/json" -d '{"question":"그거 무료야?"}'
```

---



# Persistence

PVC 사용

* Ollama Model
* Registry Data

재시작 후에도 유지

```bash
sudo kubectl get pvc
```

---

# Restart Validation

```bash
wsl --shutdown
```

재접속 후

```bash
sudo kubectl get pods
```

```bash
sudo kubectl get pvc
```

```bash
curl http://ai-agent.local
```

정상 동작 확인


# Important Notes

## Ollama Model Pull Job

Ollama Deployment가 생성되었다고 해서 모델이 자동으로 다운로드되지는 않는다.

프로젝트에서는 Kubernetes Job을 사용하여 최초 1회 모델을 다운로드한다.

```bash
sudo kubectl apply -f k8s/ollama-model-job.yaml
```

확인

```bash
sudo kubectl get jobs
```

로그 확인

```bash
sudo kubectl logs job/ollama-model-pull
```

모델 확인

```bash
sudo kubectl exec -it deploy/ollama -- ollama list
```

예시

```text
NAME
llama3.2:3b
```

주의사항

* 최초 설치 시 1회만 실행
* PVC에 모델이 저장됨
* Pod 재시작 시 재다운로드하지 않음
* PVC 삭제 시 다시 실행 필요

---

# Hosts Configuration

Ingress는 다음 Host를 사용한다.

```text
ai-agent.local
```

WSL을 종료하면 hosts 설정이 초기화될 수 있다.

WSL 실행 후 반드시 확인

```bash
cat /etc/hosts
```

없다면 추가

```bash
sudo sh -c 'echo "127.0.0.1 ai-agent.local" >> /etc/hosts'
```

Windows에서 브라우저로 접속하는 경우

```text
C:\Windows\System32\drivers\etc\hosts
```

파일에 추가

```text
127.0.0.1 ai-agent.local
```

확인

```bash
ping ai-agent.local
```

---

# API Examples

## Health Check

```bash
curl http://ai-agent.local
```

응답

```json
{
  "message": "RAG Server Running"
}
```

---

## LocalStack 질문

```bash
curl -X POST http://ai-agent.local/chat -H "Content-Type: application/json" -d '{"question":"LocalStack이 뭐야?"}'
curl -X POST http://ai-agent.local/chat -H "Content-Type: application/json" -d '{"question":"그거 무료야?"}'
```

응답 예시

```json
{
  "question":"LocalStack이 뭐야?",
  "answer":"LocalStack은 AWS 클라우드 환경을 로컬 개발 기계에서 시뮬레이션하기 위한 도구이다."
}
```

---

## 문서에 없는 질문

```bash
curl -X POST \
http://ai-agent.local/chat \
-H "Content-Type: application/json" \
-d '{"question":"PVC 백업 방법 알려줘"}'
```

응답

```json
{
  "question":"PVC 백업 방법 알려줘",
  "answer":"문서에서 찾을 수 없습니다."
}
```

---

# First Installation Order

최초 설치 시 반드시 아래 순서로 진행

```text
1. Registry 배포
2. Ollama 배포
3. Ollama Model Pull Job 실행
4. ai-agent 배포
5. Ingress 배포
6. hosts 설정
7. API 테스트
```

설치

```bash
sudo kubectl apply -f k8s/registry.yaml

sudo kubectl apply -f k8s/ollama.yaml

sudo kubectl apply -f k8s/ollama-model-job.yaml

sudo kubectl apply -f k8s/ai-agent.yaml

sudo kubectl apply -f k8s/ai-agent-ingress.yaml
```

검증

```bash
sudo kubectl get pods
sudo kubectl get svc
sudo kubectl get ingress
```

최종 테스트

```bash
curl -X POST \
http://ai-agent.local/chat \
-H "Content-Type: application/json" \
-d '{"question":"LocalStack이 뭐야?"}'
```
# Updating Documents

새로운 PDF 추가 또는 기존 PDF 수정 시에는 반드시 FAISS 인덱스를 재생성해야 한다.

예시

```text
docs/
 ├── infra.pdf
 ├── monitoring.pdf
 ├── tracing.pdf
 └── new-document.pdf
```

---

## 1. PDF 추가

새 문서를 docs 폴더에 복사

```bash
cp new-document.pdf docs/
```

---

## 2. FAISS 재생성

```bash
python app/faiss_store.py
```

결과

```text
faiss_index/
```

새로운 벡터 데이터 생성

---

## 3. Docker 이미지 재빌드

버전 증가

```bash
sudo docker build -t ai-agent:0.2 .
```

---

## 4. Registry Push

```bash
sudo docker tag \
ai-agent:0.2 \
localhost:30500/ai-agent:0.2
```

```bash
sudo docker push \
localhost:30500/ai-agent:0.2
```

---

## 5. Deployment 업데이트

```bash
sudo kubectl set image deployment/ai-agent \
ai-agent=localhost:30500/ai-agent:0.2
```

---

## 6. Rollout 확인

```bash
sudo kubectl rollout status deployment/ai-agent
```

---

## 7. 동작 검증

새로 추가한 문서 내용 질의

```bash
curl -X POST \
http://ai-agent.local/chat \
-H "Content-Type: application/json" \
-d '{"question":"새 문서에 있는 내용"}'
```

---

# Important

PDF만 변경되더라도 아래 과정은 반드시 수행해야 한다.

```text
PDF 변경
↓
FAISS 재생성
↓
Docker Build
↓
Registry Push
↓
Deployment Update
```

현재 구조에서는 FAISS 인덱스가 Docker 이미지 안에 포함되어 있기 때문이다.

PDF만 교체한다고 자동으로 반영되지 않는다.

```
```
