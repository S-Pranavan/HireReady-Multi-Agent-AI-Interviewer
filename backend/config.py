"""
Configuration management for HireReady application.
Loads environment variables and provides centralized settings.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Google Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hireready.db")

# ChromaDB Configuration
CHROMA_PATH = os.getenv("CHROMA_PATH", "./chroma_db")
CHROMA_COLLECTION_NAME = "job_knowledge"

# Application Settings
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))

# Security Settings
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Interview Configuration
MAX_QUESTIONS = 10
MIN_QUESTIONS = 5
MAX_SCORE = 10  # 0-10 scale
MIN_QUESTIONS = 5
MAX_SCORE = 10  # 0-10 scale
PASSING_SCORE = 6  # 60% threshold (out of 10)

# Grading rubric
GRADING_RUBRIC = {
    10: "Perfect, expert-level response with deep insight and examples",
    9: "Excellent answer, near perfect",
    8: "Strong, correct answer with good detail",
    6: "Competent but basic or minor missing details",
    4: "Partially correct; misses key parts",
    2: "Very incomplete or vague",
    0: "No answer / irrelevant / completely incorrect"
}

# PII Patterns (will be used by pii_redactor)
PII_PATTERNS = {
    "email": r"\b[\w\.-]+@[\w\.-]+\.\w+\b",
    "phone_sri_lanka": r"\b(?:\+94|0)?7\d{8}\b",
    "phone_international": r"\b\+?\d{1,3}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}\b",
    "nic_sri_lanka": r"\b\d{9}[VXvx]\b|\b\d{12}\b",  # Old format (9 digits + V/X) or new format (12 digits)
    "ssn": r"\b\d{3}-\d{2}-\d{4}\b"
}

# Keywords indicating irrelevant or non-serious answers
IRRELEVANT_KEYWORDS = [
    "i don't know",
    "no idea",
    "skip",
    "pass",
    "next question",
    "whatever",
    "test",
    "asdf",
    "asd",
    "123",
    "abc"
]
