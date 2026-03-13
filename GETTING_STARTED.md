# HireReady - Getting Started Guide

## Prerequisites

Before starting, ensure you have:
- Python 3.9 or higher installed
- A Google Gemini API key (free tier available)
- Git (optional, for cloning)

## Installation

### Option 1: Quick Start (Windows)

1. Download/extract the project to `E:\AIOT Assignment\hireready\`
2. Double-click `start.bat`
3. Follow the prompts

That's it! The script will:
- Create a virtual environment
- Install all dependencies
- Set up configuration files
- Load the knowledge base
- Start the server

### Option 2: Manual Installation

```bash
# Navigate to project directory
cd "E:\AIOT Assignment\hireready"

# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.template .env  # Windows
cp .env.template .env    # Linux/Mac

# Edit .env and add your API key
notepad .env  # or use any text editor
```

In `.env`, add:
```
GEMINI_API_KEY=your_actual_api_key_here
```

Get your free API key at: https://makersuite.google.com/app/apikey

```bash
# Load knowledge base
python backend/rag/ingest.py

# Start the server
cd backend
python main.py
```

## Testing the System

### 1. Run PII Security Test
```bash
python backend/tests/test_pii_redactor.py
```

Expected output:
```
✅ ALL TESTS PASSED
```

### 2. Run System Demo
```bash
python backend/demo.py
```

This demonstrates:
- CV upload with PII redaction
- Intent classification
- Question generation (if API key set)
- Report generation

### 3. Interactive CLI
```bash
python backend/cli.py
```

Choose from menu:
1. Intent Classifier - Test planner agent
2. Question Generator - Generate sample questions
3. PII Redactor - Test PII masking
4. RAG Query - Search knowledge base

### 4. API Testing

Start the server:
```bash
cd backend
python main.py
```

Open your browser to:
- **Swagger UI**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000

## Using the API

### Step-by-Step Example

#### 1. Upload CV
```http
POST http://localhost:8000/api/upload-cv
Content-Type: application/json

{
  "cv_text": "Jane Doe, Software Developer, 3 years Python experience...",
  "target_role": "backend_engineer",
  "experience_level": "junior"
}
```

Save the `session_token` from the response.

#### 2. Start Interview
```http
POST http://localhost:8000/api/start-interview
Content-Type: application/json

{
  "candidate_id": "<session_token_from_step_1>",
  "target_role": "backend_engineer"
}
```

You'll receive the first question.

#### 3. Answer Questions
```http
POST http://localhost:8000/api/answer
Content-Type: application/json

{
  "session_token": "<your_session_token>",
  "question_id": "q_0",
  "answer_text": "Your detailed answer here..."
}
```

Continue answering until interview completes.

#### 4. Get Report
```http
GET http://localhost:8000/api/report/<session_token>
```

Receive your job-readiness report with:
- Overall score
- Strengths & weaknesses
- Gap analysis
- Learning recommendations

## Troubleshooting

### "GEMINI_API_KEY is required"
**Solution**: Add your API key to `.env` file

### "ModuleNotFoundError"
**Solution**: Activate virtual environment and install requirements:
```bash
venv\Scripts\activate
pip install -r requirements.txt
```

### "ChromaDB not initialized"
**Solution**: Load the knowledge base:
```bash
python backend/rag/ingest.py
```

### Port 8000 already in use
**Solution**: Change port in `.env`:
```
PORT=8001
```

## Next Steps

### For Development
- Explore the code in `backend/` directory
- Add more questions to `data/rag_knowledge.csv`
- Extend agents in `backend/agents/`

### For Deployment
- Set up PostgreSQL for persistent storage
- Deploy to GCP Cloud Run or Heroku
- Add authentication/authorization
- Build React frontend

### For Assignment
- Review `PROJECT_SUMMARY.md` for overview
- Check `walkthrough.md` for implementation details
- Run all demos for your presentation
- Document your additions/modifications

## Additional Resources

- **API Examples**: See `API_EXAMPLES.md`
- **Project Summary**: See `PROJECT_SUMMARY.md`
- **Full Documentation**: See `README.md`
- **Implementation Details**: See `walkthrough.md`

## Getting Help

If you encounter issues:
1. Check the error message carefully
2. Review this guide
3. Check `README.md` for detailed documentation
4. Ensure all prerequisites are met
5. Verify `.env` configuration

---

**Ready to start?** Run `start.bat` and begin your interview! 🚀
