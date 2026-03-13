# Sample API Request Examples

This file contains example API requests you can use to test HireReady via curl, Postman, or the Swagger UI.

## 1. Upload CV

```bash
curl -X POST "http://localhost:8000/api/upload-cv" \
  -H "Content-Type: application/json" \
  -d '{
    "cv_text": "John Doe\nEmail: john@example.com\nPhone: +94771234567\n\nExperience:\n- 3 years Python development\n- Built REST APIs with FastAPI\n- PostgreSQL and MongoDB experience\n\nSkills: Python, FastAPI, SQL, Docker",
    "target_role": "backend_engineer",
    "experience_level": "junior"
  }'
```

**Expected Response:**
```json
{
  "candidate_id": "candidate_abc123",
  "session_token": "session_xyz789",
  "message": "CV uploaded successfully. PII has been redacted for privacy.",
  "pii_detected": true,
  "pii_count": {
    "email": 1,
    "phone_sri_lanka": 1,
    "nic_sri_lanka": 0
  }
}
```

---

## 2. Start Interview

```bash
curl -X POST "http://localhost:8000/api/start-interview" \
  -H "Content-Type: application/json" \
  -d '{
    "candidate_id": "session_xyz789",
    "target_role": "backend_engineer",
    "experience_level": "junior"
  }'
```

**Expected Response:**
```json
{
  "question": {
    "question_id": "q_0",
    "question_text": "Explain how you would design a REST API for a user management system. What HTTP methods would you use?",
    "difficulty": "medium",
    "current_question_number": 1,
    "total_questions": 10
  },
  "session_token": "session_xyz789",
  "progress_percentage": 0
}
```

---

## 3. Submit Answer (Good Answer)

```bash
curl -X POST "http://localhost:8000/api/answer" \
  -H "Content-Type: application/json" \
  -d '{
    "session_token": "session_xyz789",
    "question_id": "q_0",
    "answer_text": "I would use GET to retrieve users, POST to create new users, PUT to update existing users, and DELETE to remove users. For example: GET /api/users returns all users, GET /api/users/123 returns a specific user, POST /api/users creates a new user with JSON payload, PUT /api/users/123 updates user 123, and DELETE /api/users/123 removes user 123.",
    "is_audio": false
  }'
```

**Expected Response:**
```json
{
  "feedback": {
    "grade": 4,
    "feedback": "Excellent explanation of REST API design with clear examples",
    "is_correct": true,
    "explanation": null,
    "learning_resources": null
  },
  "next_question": {
    "question_id": "q_1",
    "question_text": "What is the difference between SQL JOIN types?",
    "difficulty": "medium",
    "current_question_number": 2,
    "total_questions": 10
  },
  "interview_completed": false
}
```

---

## 4. Submit Answer (Expressing Doubt)

```bash
curl -X POST "http://localhost:8000/api/answer" \
  -H "Content-Type: application/json" \
  -d '{
    "session_token": "session_xyz789",
    "question_id": "q_1",
    "answer_text": "I am not sure about SQL JOINs. Can you explain what they are?",
    "is_audio": false
  }'
```

**Expected Response:**
```json
{
  "feedback": {
    "grade": 2,
    "feedback": "SQL JOINs combine rows from multiple tables based on related columns...",
    "is_correct": false,
    "explanation": "JOINs are used to retrieve data from multiple tables. INNER JOIN returns matching rows...",
    "learning_resources": [
      "SQL Tutorial - W3Schools",
      "Khan Academy SQL Course"
    ]
  },
  "next_question": {
    "question_id": "q_2",
    "question_text": "...",
    "difficulty": "medium",
    "current_question_number": 3,
    "total_questions": 10
  },
  "interview_completed": false
}
```

---

## 5. Get Session Status

```bash
curl -X GET "http://localhost:8000/api/session/session_xyz789"
```

**Expected Response:**
```json
{
  "session_id": "session_xyz789",
  "candidate_id": "candidate_abc123",
  "status": "active",
  "current_question_index": 3,
  "total_questions": 3,
  "average_score": 3.0,
  "created_at": "2026-01-04T02:15:00"
}
```

---

## 6. Get Final Report

```bash
curl -X GET "http://localhost:8000/api/report/session_xyz789"
```

**Expected Response:**
```json
{
  "candidate_id": "candidate_abc123",
  "target_role": "backend_engineer",
  "experience_level": "junior",
  "overall_score": 3.33,
  "total_questions": 10,
  "scores": [4, 2, 3, 5, 3, 2, 4, 3, 4, 3],
  "strengths": ["API Design", "Python", "Docker"],
  "weaknesses": ["Database Basics", "Concurrency"],
  "gap_analysis": [
    {
      "skill": "Database Basics",
      "current_score": 2.0,
      "expected_score": 3.5,
      "gap": 1.5,
      "priority": "high"
    }
  ],
  "learning_recommendations": [
    {
      "topic": "Database Basics",
      "title": "Master Database Basics",
      "url": "https://www.khanacademy.org/computing/computer-programming/sql",
      "description": "Comprehensive learning path for Database Basics"
    }
  ],
  "is_ready": false,
  "generated_at": "2026-01-04T02:30:00"
}
```

---

## Testing with Swagger UI

1. Start the server: `python backend/main.py`
2. Open: http://localhost:8000/docs
3. Click "Try it out" on any endpoint
4. Fill in the request body
5. Click "Execute"

---

## Testing with Python

```python
import requests

# Upload CV
response = requests.post("http://localhost:8000/api/upload-cv", json={
    "cv_text": "Your CV here...",
    "target_role": "backend_engineer",
    "experience_level": "junior"
})

data = response.json()
session_token = data["session_token"]

# Start interview
response = requests.post("http://localhost:8000/api/start-interview", json={
    "candidate_id": session_token,
    "target_role": "backend_engineer"
})

# Submit answer
response = requests.post("http://localhost:8000/api/answer", json={
    "session_token": session_token,
    "question_id": "q_0",
    "answer_text": "Your answer here..."
})

print(response.json())
```

---

## Common Issues

**Error: "GEMINI_API_KEY is required"**
- Solution: Add your API key to `.env` file

**Error: "Session not found"**
- Solution: Use the correct `session_token` from the upload-cv response

**Error: "ChromaDB not initialized"**
- Solution: Run `python backend/rag/ingest.py` first
