
import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def test_no_cv_flow():
    print("Testing 'No CV' flow with multipart/form-data...")
    
    # 1. Upload CV Phase (No CV)
    upload_url = f"{BASE_URL}/api/upload-cv"
    
    # Simulate FormData payload
    data = {
        "target_role": "software_engineer",
        "experience_level": "junior",
        "no_cv": "true"
    }
    
    try:
        response = requests.post(upload_url, data=data)
        
        if response.status_code != 200:
            print(f"FAILED: Upload CV step returned {response.status_code}")
            print(f"Response: {response.text}")
            return
            
        result = response.json()
        print(f"Upload Success: {json.dumps(result, indent=2)}")
        
        session_token = result.get("session_token")
        if not session_token:
            print("FAILED: No session_token returned")
            return
            
        print(f"\nProceeding to Start Interview with token: {session_token}")
        
        # 2. Start Interview Phase
        start_url = f"{BASE_URL}/api/start-interview"
        
        # Note: The original code in CVUpload.jsx sends candidate_id as the session_token
        # The backend expects StartInterviewRequest which has candidate_id
        start_payload = {
            "candidate_id": session_token, # Using session_token as candidate_id as per frontend logic
            "target_role": "software_engineer",
            "experience_level": "junior"
        }
        
        start_response = requests.post(start_url, json=start_payload)
        
        if start_response.status_code != 200:
            print(f"FAILED: Start Interview step returned {start_response.status_code}")
            print(f"Response: {start_response.text}")
        else:
            print(f"Start Interview Success: {json.dumps(start_response.json(), indent=2)}")
            
    except Exception as e:
        print(f"Exception Occurred: {e}")

if __name__ == "__main__":
    test_no_cv_flow()
