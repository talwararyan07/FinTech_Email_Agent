import os
import requests

api_key = os.environ.get("GROQ_API_KEY")
if not api_key:
    print("NO GROQ API KEY")
    exit(1)

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

resp = requests.get("https://api.groq.com/openai/v1/models", headers=headers)
if resp.status_code != 200:
    print("Failed to get models", resp.text)
    exit(1)

models = resp.json().get('data', [])
model_ids = [m['id'] for m in models]
print("Models available:", model_ids)

working_model = None
for model_id in model_ids:
    print(f"Testing model {model_id}...")
    res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json={
        "model": model_id,
        "messages": [{"role": "user", "content": "hi"}],
        "max_tokens": 10
    })
    if res.status_code == 200:
        print(f"Model {model_id} works!")
        working_model = model_id
        break
    else:
        print(f"Model {model_id} returned {res.status_code}: {res.text}")

print(f"WORKING_MODEL_FOUND: {working_model}")