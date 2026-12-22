import requests

BASE_URL = "http://localhost:8000"

# Conversation 1: Order query with FORMAL tone
requests.post(
    f"{BASE_URL}/chat",
    json={"session_id": "conv-1", "message": "What is the status of order ORD-5001?"}
)
res1 = requests.post(
    f"{BASE_URL}/draft-email",
    json={"session_id": "conv-1", "tone": "formal"}
)
print("=== Conversation 1 (Formal) ===")
print(res1.json())

# Conversation 2: Return policy query with FRIENDLY tone
requests.post(
    f"{BASE_URL}/chat",
    json={"session_id": "conv-2", "message": "What is the company return policy window?"}
)
res2 = requests.post(
    f"{BASE_URL}/draft-email",
    json={"session_id": "conv-2", "tone": "friendly"}
)
print("\n=== Conversation 2 (Friendly) ===")
print(res2.json())
