import requests

response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "llama3.2:3b",
        "prompt": "LocalStack이 무엇인지 한 문장으로 설명해줘.",
        "stream": False
    }
)

print(response.json()["response"])