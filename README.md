# HireReady - Multi-Agent Job Readiness Assessment System

HireReady is an AI-powered job-readiness assessment platform that replaces traditional keyword-based ATS screening with conversational technical interviews. Using Google Gemini LLM and multi-agent orchestration, it provides personalized feedback and learning recommendations.

## Features

- **Multi-Agent Architecture**: Planner, Interviewer, Specialist (RAG), and Report Generator agents
- **Conversational Assessment**: Dynamic, adaptive technical interviews
- **PII Protection**: Automatic redaction of personally identifiable information
- **RAG-Powered Explanations**: ChromaDB-backed knowledge base for concept clarification
- **Personalized Reports**: Job-readiness scores, gap analysis, and learning recommendations
- **RESTful API**: Complete FastAPI backend for easy integration

## Project Structure

```
hireready/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration management
│   ├── schemas.py              # Pydantic data models
│   ├── state.py                # Interview state management
│   ├── pii_redactor.py         # PII redaction utility
│   ├── langgraph_flow.py       # Multi-agent orchestration
│   │
│   ├── agents/
│   │   ├── planner.py          # Intent classification & routing
│   │   ├── interviewer.py      # Question generation & grading
│   │   ├── specialist.py       # RAG-based explanations
│   │   └── report.py           # Report generation
│   │
│   └── rag/
│       ├── chroma_client.py    # ChromaDB client
│       └── ingest.py           # Knowledge base ingestion
│
├── data/
│   └── rag_knowledge.csv       # Job expectations & resources
│
├── requirements.txt            # Python dependencies
├── .env.template               # Environment variables template
└── README.md                   # This file
```

## Quick Start

### 1. Prerequisites

- Python 3.9+
- Google Gemini API key (free tier available)

### 2. Installation

```bash
# Clone or navigate to the project directory
cd hireready

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

Create a `.env` file from the template:

```bash
copy .env.template .env  # Windows
cp .env.template .env    # Linux/Mac
```

Edit `.env` and add your Gemini API key:

```
GEMINI_API_KEY=your_actual_api_key_here
```

Get a free API key at: https://makersuite.google.com/app/apikey

### 4. Set Up Knowledge Base

Load the job expectations knowledge base into ChromaDB:

```bash
cd backend
python rag/ingest.py
```

You should see: ✓ Knowledge base loaded successfully!

### 5. Run the Server

```bash
cd backend
python main.py
```

The API will start at `http://localhost:8000`

API Documentation (Swagger UI): `http://localhost:8000/docs`

## API Endpoints

### Upload CV
```http
POST /api/upload-cv
Content-Type: application/json

{
  "cv_text": "Your CV text here...",
  "target_role": "software_engineer",
  "experience_level": "junior"
}
```

### Start Interview
```http
POST /api/start-interview
Content-Type: application/json

{
  "candidate_id": "candidate_xxxx",
  "target_role": "backend_engineer",
  "experience_level": "junior"
}
```

### Submit Answer
```http
POST /api/answer
Content-Type: application/json

{
  "session_token": "session_xxxx",
  "question_id": "q_0",
  "answer_text": "Your answer here..."
}
```

### Get Report
```http
GET /api/report/{session_token}
```

## Agent Architecture

### 1. Planner Agent
- **Role**: Intent classification and flow routing
- **Logic**: Classifies user input as ANSWER, DOUBT, or FINISH
- **Output**: Routes to appropriate next agent

### 2. Interviewer Agent
- **Role**: Question generation and answer grading
- **Model**: Google Gemini 1.5 Flash
- **Grading**: 0-5 scale with detailed feedback

### 3. Specialist Agent (RAG)
- **Role**: Concept explanations and learning resources
- **Backend**: ChromaDB vector database
- **Data**: 22 role-specific job expectations and resources

### 4. Report Generator
- **Role**: Final assessment report creation
- **Output**: Scores, strengths, weaknesses, gap analysis, learning path

## Supported Roles

- Software Engineer
- Backend Engineer
- Frontend Engineer
- DevOps Engineer
- Data Analyst
- Data Scientist
- ML Engineer
- QA Engineer
- Cybersecurity Analyst
- Product Manager
- Mobile Engineer

## Technology Stack

- **Backend**: FastAPI (Python)
- **Orchestration**: LangGraph
- **LLM**: Google Gemini (Free Tier)
- **Vector DB**: ChromaDB (local)
- **Validation**: Pydantic

## Development

### Running Tests

```bash
# Install dev dependencies
pip install pytest pytest-cov

# Run tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=backend --cov-report=html
```

### Adding New Knowledge

Edit `data/rag_knowledge.csv` and re-run the ingestion:

```bash
python backend/rag/ingest.py
```

### Environment Variables

See `.env.template` for all configuration options.

## Security & Privacy

- **PII Redaction**: All user inputs are automatically scanned and redacted for emails, phone numbers, and national IDs
- **No Data Retention**: Session data stored in-memory only (for MVP)
- **Prompt Guardrails**: System prompts prevent LLM from exposing sensitive info

## Limitations (MVP)

- In-memory session storage (use Redis/DB for production)
- No authentication/authorization
- Text-only interviews (no voice STT/TTS yet)
- Free Gemini tier rate limits apply

## Next Steps / Roadmap

- [ ] Persistent session storage (PostgreSQL/Redis)
- [ ] User authentication with JWT
- [ ] Frontend React application
- [ ] Voice interview support (STT/TTS)
- [ ] Enhanced question bank (100+ questions per role)
- [ ] Admin dashboard for question management
- [ ] Integration with real ATS platforms
- [ ] Deployment to Cloud Run / Heroku

## Contributing

This is an academic project (AIOT Assignment). For collaboration:

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## License

Academic Use Only - AIOT Assignment Project

## Authors

- [Your Name] - Initial development for AIOT course

## Acknowledgments

- Google Gemini for LLM capabilities
- LangGraph for agent orchestration
- ChromaDB for vector storage
- FastAPI for API framework

---

**Need Help?** Check the API docs at `/docs` or review the PRD in the project documentation.
