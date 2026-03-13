# HireReady - Configuration Guide

## ✅ What's Working Now

Based on the latest test results:

- ✅ **LangGraph Architecture**: All 4 nodes verified (Planner, Interviewer, Specialist, Report)
- ✅ **CV Upload**: Working perfectly with PII redaction
- ✅ **API Server**: Running on http://localhost:8000
- ✅ **Dependencies**: All installed successfully

## ⚙️ Required: Gemini API Key Setup

To enable **question generation** and **answer grading**, you need a Gemini API key:

### Step 1: Get Your Free API Key

1. Visit: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key (starts with `AIza...`)

### Step 2: Configure the Key

**Option A: Using .env file (Recommended)**

Create/edit `.env` file in the `hireready` directory:

```bash
# From the hireready directory
notepad .env
```

Add this line:
```
GEMINI_API_KEY=your_actual_api_key_here
```

**Option B: Set Environment Variable**

Windows PowerShell:
```powershell
$env:GEMINI_API_KEY="your_actual_api_key_here"
```

### Step 3: Restart the Server

```powershell
# Stop current server (CTRL+C in the terminal running it)
# Then restart:
cd "E:\AIOT Assignment\hireready\backend"
python main.py
```

## 🧪 Testing the Complete System

Once the API key is configured, run the complete test:

```powershell
cd "E:\AIOT Assignment\hireready\backend"
python test_complete_system.py
```

This will test:
1. ✅ CV Upload with PII Redaction
2. ✅ Interview Start with Gemini Question Generation
3. ✅ Answer Submission → Planner → Interviewer (Gemini Grading)
4. ✅ Doubt Expression → Planner → Specialist (RAG Retrieval)
5. ✅ Report Generation with Gap Analysis

## 📊 LangGraph Flow Verification

The system implements exactly the flow from your diagram:

```
Start Interview
      ↓
┌─────────────┐
│ Planner     │ ← Classifies intent
│ Node        │
└─────────────┘
      ↓
   Routes to:
      ├─ ANSWER   → Interviewer Node (Gemini grades, asks next Q)
      ├─ DOUBT    → Specialist Node (RAG explains concept)
      └─ FINISH   → Report Node (Generate final report)
      ↓
End - Generate Report
```

## 🔍 What Each Node Does

### 1. Planner Node
- **File**: `backend/agents/planner.py`
- **Purpose**: Analyzes user input to classify intent
- **Outputs**:
  - `ANSWER`: User is answering the question
  - `DOUBT`: User needs help/explanation
  - `FINISH`: User wants to end interview

### 2. Interviewer Node  
- **File**: `backend/agents/interviewer.py`
- **Uses**: Google Gemini 1.5 Flash
- **Functions**:
  - Generates role-specific technical questions
  - Grades answers on 0-5 scale
  - Provides detailed feedback
  - Suggests next topics

### 3. Specialist Node
- **File**: `backend/agents/specialist.py`
- **Uses**: ChromaDB (RAG)
- **Functions**:
  - Retrieves relevant explanations from knowledge base
  - Provides learning resources
  - Offers concept clarifications

### 4. Report Generator Node
- **File**: `backend/agents/report.py`
- **Functions**:
  - Calculates overall readiness score
  - Identifies strengths (score ≥ 4)
  - Highlights weaknesses (score < 3)
  - Performs gap analysis
  - Suggests personalized learning path

## 🗄️ RAG Knowledge Base

The knowledge base is stored in:
- **Source**: `data/rag_knowledge.csv` (22 entries)
- **Vector DB**: ChromaDB (`chroma_db/` directory)
- **Coverage**: 11 job roles, multiple skill levels

To reload knowledge base:
```powershell
cd "E:\AIOT Assignment\hireready\backend"
python rag/ingest.py
```

## 🌐 Using the API

### Scenario 1: With CV Upload

```http
# 1. Upload CV
POST http://localhost:8000/api/upload-cv
{
  "cv_text": "Your CV text here...",
  "target_role": "backend_engineer",
  "experience_level": "junior"
}

# 2. Start Interview (automatic)
# Returns first question

# 3. Submit Answers
POST http://localhost:8000/api/answer
{
  "session_token": "from_step_1",
  "question_id": "q_0",
  "answer_text": "Your answer..."
}

# 4. Get Report
GET http://localhost:8000/api/report/{session_token}
```

### What Happens Behind the Scenes

1. **CV Upload** → PII Redaction → Create Session
2. **Start Interview** → Interviewer generates Q1 using Gemini
3. **User Answers**:
   - Planner analyzes → Routes to appropriate node
   - If ANSWER → Interviewer grades with Gemini
   - If DOUBT → Specialist queries RAG
   - If FINISH → Report Generator compiles results
4. **Report** → Gap analysis, recommendations, final score

## 🎯 Supported Job Roles

- Software Engineer
- Backend Engineer
- Frontend Engineer
- DevOps Engineer
- Data Analyst
- Data Scientist
- ML Engineer
- QA Engineer
- Product Manager
- Security Engineer
- Full Stack Engineer

## 📈 Grading System

- **5/5**: Excellent - Comprehensive answer with examples
- **4/5**: Good - Solid understanding
- **3/5**: Average - Basic understanding
- **2/5**: Below Average - Needs improvement
- **1/5**: Poor - Significant gaps
- **0/5**: No answer or completely incorrect

## 🚀 Quick Verification Commands

```powershell
# Test PII Redaction
python backend\tests\test_pii_redactor.py

# Test Complete Flow
python backend\test_complete_system.py

# Run Interactive Demo
python backend\demo.py

# CLI Testing Tool
python backend\cli.py
```

## ⚠️ Current Limitations (MVP)

- ✅ CV upload works, but no step-by-step CV collection yet
- ✅ In-memory session storage (will be lost on server restart)
- ✅ Text-only (no voice/audio support yet)
- ✅ No authentication/authorization

## 🔧 Troubleshooting

### "GEMINI_API_KEY is required"
→ Set the API key in `.env` file

### "ChromaDB not initialized"
→ Run: `python backend/rag/ingest.py`

### "Session not found"
→ Use the correct session_token from CV upload response

### Server won't start
→ Check if port 8000 is available
→ Try: `python -m uvicorn main:app --port 8001`

## ✨ Next Step

**Set your Gemini API key and restart the server to unlock full functionality!**

Then test with:
```powershell
python backend\test_complete_system.py
```
