import os
import json
import urllib.request
import urllib.error
from dotenv import load_dotenv

load_dotenv(".env")

api_key = os.getenv("AI_API_KEY")
base_url = os.getenv("AI_BASE_URL")
model = os.getenv("AI_MODEL")

print("Provider:", os.getenv("AI_PROVIDER"))
print("Model:", model)
print("Base URL:", base_url)
print("API Key loaded:", bool(api_key))

payload = {
    "model": model,
    "messages": [
        {"role": "user", "content": "Reply exactly: API WORKING"}
    ],
    "max_tokens": 200,
}

request = urllib.request.Request(
    f"{base_url.rstrip('/')}/chat/completions",
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    },
    method="POST",
)

try:
    with urllib.request.urlopen(request, timeout=60) as response:
        print("\nHTTP Status:", response.status)
        print("Response:", response.read().decode("utf-8"))

except urllib.error.HTTPError as e:
    print("\nHTTP Status:", e.code)
    print("Response:", e.read().decode("utf-8"))

except Exception as e:
    print("\nError:", str(e))