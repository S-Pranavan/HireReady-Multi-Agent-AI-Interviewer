import requests
import json

# Test the answer endpoint
session_data = {
    "session_token": "test_debug_session",
    "question_id": "q1",
    "answer_text": "test answer"
}

print("Testing /api/answer endpoint...")
try:
    response = requests.post("http://localhost:8000/api/answer", json=session_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
