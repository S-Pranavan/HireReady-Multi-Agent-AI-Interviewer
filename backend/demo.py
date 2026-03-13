"""
Sample demo to test the complete HireReady workflow.
This script simulates a candidate going through an interview.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from schemas import JobRole, ExperienceLevel, CVUploadRequest, StartInterviewRequest, AnswerSubmissionRequest
import json


def print_section(title):
    """Print formatted section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")


def demo_cv_upload():
    """Demonstrate CV upload with PII redaction"""
    print_section("DEMO 1: CV Upload with PII Redaction")
    
    sample_cv = """
    John Doe
    Email: john.doe@example.com
    Phone: +94 77 1234567
    NIC: 199512345678V
    
    EDUCATION
    BSc Computer Science - University of Colombo (2015-2019)
    
    SKILLS
    - Python, FastAPI, Django
    - PostgreSQL, MongoDB
    - Docker, Kubernetes
    - REST API Design
    
    EXPERIENCE
    Backend Developer - Tech Corp (2020-2023)
    - Built microservices handling 1M+ requests/day
    - Optimized database queries reducing latency by 40%
    - Implemented CI/CD pipelines
    
    Junior Developer - StartupXYZ (2019-2020)
    - Developed REST APIs using Flask
    - Worked with MongoDB and Redis
    """
    
    print("Original CV (first 200 chars):")
    print(sample_cv[:200] + "...\n")
    
    # Test PII redaction
    from pii_redactor import redact_pii, count_pii_instances
    
    redacted_cv = redact_pii(sample_cv)
    pii_counts = count_pii_instances(sample_cv)
    
    print("PII Detected:")
    for pii_type, count in pii_counts.items():
        if count > 0:
            print(f"  - {pii_type}: {count} instance(s)")
    
    print("\nRedacted CV (first 200 chars):")
    print(redacted_cv[:200] + "...\n")
    
    # Prepare request
    request = CVUploadRequest(
        cv_text=sample_cv,
        target_role=JobRole.BACKEND_ENGINEER,
        experience_level=ExperienceLevel.JUNIOR
    )
    
    print("✓ CV Upload Request prepared")
    print(f"  Role: {request.target_role.value}")
    print(f"  Level: {request.experience_level.value}")
    
    return redacted_cv


def demo_intent_classification():
    """Demonstrate intent classification"""
    print_section("DEMO 2: Intent Classification (Planner Agent)")
    
    from agents import PlannerAgent
    
    planner = PlannerAgent()
    
    test_inputs = [
        "REST APIs use HTTP methods like GET, POST, PUT, DELETE to perform CRUD operations",
        "I'm not sure what caching is, can you explain?",
        "I don't know the answer to this question",
        "I want to finish the interview now"
    ]
    
    for i, user_input in enumerate(test_inputs, 1):
        intent, confidence = planner.classify_intent(user_input)
        print(f"{i}. Input: \"{user_input[:60]}...\"")
        print(f"   → Intent: {intent.value.upper()}")
        print(f"   → Confidence: {confidence:.0%}\n")


def demo_question_generation():
    """Demonstrate question generation"""
    print_section("DEMO 3: Question Generation (Interviewer Agent)")
    
    try:
        from agents import InterviewerAgent
        
        interviewer = InterviewerAgent()
        
        print("Generating questions for Backend Engineer (Junior level):\n")
        
        topics = ["API Design", "Database Basics", "Python"]
        
        for topic in topics:
            question = interviewer.generate_question(
                role=JobRole.BACKEND_ENGINEER,
                experience_level=ExperienceLevel.JUNIOR,
                topic=topic,
                difficulty="medium"
            )
            print(f"Topic: {topic}")
            print(f"Q: {question}\n")
    
    except ValueError as e:
        print(f"⚠️  Skipped: {e}")
        print("   Set GEMINI_API_KEY in .env to test question generation\n")


def demo_grading():
    """Demonstrate answer grading"""
    print_section("DEMO 4: Answer Grading (Interviewer Agent)")
    
    try:
        from agents import InterviewerAgent
        
        interviewer = InterviewerAgent()
        
        question = "Explain what a REST API is and give an example of an HTTP method."
        
        answers = [
            {
                "quality": "Excellent",
                "text": "A REST API is an architectural style for building web services using HTTP. It uses standard HTTP methods: GET to retrieve data, POST to create new resources, PUT to update existing ones, and DELETE to remove resources. For example, GET /api/users/123 retrieves user 123."
            },
            {
                "quality": "Poor",
                "text": "It's something to do with APIs and websites."
            }
        ]
        
        for answer_data in answers:
            print(f"Answer Quality: {answer_data['quality']}")
            print(f"Answer: \"{answer_data['text'][:80]}...\"\n")
            
            grade, feedback, resources = interviewer.grade_answer(
                question=question,
                candidate_answer=answer_data['text'],
                topic="API Design"
            )
            
            print(f"→ Grade: {grade}/5")
            print(f"→ Feedback: {feedback}")
            if resources:
                print(f"→ Suggested Resources: {', '.join(resources[:2])}")
            print()
    
    except ValueError as e:
        print(f"⚠️  Skipped: {e}")
        print("   Set GEMINI_API_KEY in .env to test grading\n")


def demo_rag_explanation():
    """Demonstrate RAG-based explanations"""
    print_section("DEMO 5: RAG Explanations (Specialist Agent)")
    
    try:
        from rag import query_knowledge
        from agents import SpecialistAgent
        
        specialist = SpecialistAgent()
        
        queries = [
            ("API design best practices", "backend_engineer"),
            ("React hooks", "frontend_engineer")
        ]
        
        for query, role in queries:
            print(f"Query: \"{query}\" (Role: {role})")
            
            results = query_knowledge(query, role=role, n_results=1)
            
            if results:
                result = results[0]
                metadata = result.get('metadata', {})
                
                print(f"  → Skill: {metadata.get('skill', 'N/A')}")
                print(f"  → Explanation: {metadata.get('explanation', 'N/A')[:100]}...")
                print(f"  → Resource: {metadata.get('learning_resource', 'N/A')[:60]}...")
            else:
                print("  → No results found (knowledge base may not be loaded)")
            print()
    
    except Exception as e:
        print(f"⚠️  Error: {e}")
        print("   Run 'python backend/rag/ingest.py' to load knowledge base\n")


def demo_report_generation():
    """Demonstrate report generation"""
    print_section("DEMO 6: Report Generation")
    
    from agents import ReportGenerator
    
    # Simulate interview data
    questions = [
        {"id": "q_0", "text": "Explain REST API", "topic": "API Design", "difficulty": "medium"},
        {"id": "q_1", "text": "What is SQL JOIN?", "topic": "Database Basics", "difficulty": "easy"},
        {"id": "q_2", "text": "Explain async/await", "topic": "Concurrency", "difficulty": "hard"}
    ]
    
    answers = [
        "REST APIs use HTTP methods for CRUD operations...",
        "JOIN combines rows from multiple tables...",
        "I'm not sure about async/await"
    ]
    
    scores = [4, 5, 1]  # Good, Excellent, Poor
    feedbacks = [
        "Good understanding, minor details missing",
        "Excellent explanation with examples",
        "Needs more study on concurrency concepts"
    ]
    
    report_gen = ReportGenerator()
    
    report = report_gen.generate_report(
        candidate_id="demo_candidate",
        target_role="backend_engineer",
        experience_level="junior",
        questions=questions,
        answers=answers,
        scores=scores,
        feedbacks=feedbacks
    )
    
    print("Job Readiness Report:")
    print(f"  Overall Score: {report.overall_score}/5.0")
    print(f"  Status: {'✓ READY' if report.is_ready else '✗ NEEDS IMPROVEMENT'}")
    print(f"  Questions: {report.total_questions}")
    print(f"\n  Strengths:")
    for strength in report.strengths:
        print(f"    • {strength}")
    
    print(f"\n  Areas for Improvement:")
    for weakness in report.weaknesses:
        print(f"    • {weakness}")
    
    if report.gap_analysis:
        print(f"\n  Top Gap:")
        gap = report.gap_analysis[0]
        print(f"    Skill: {gap.skill}")
        print(f"    Current: {gap.current_score}/5.0 | Expected: {gap.expected_score}/5.0")
        print(f"    Priority: {gap.priority.upper()}")


def main():
    """Run all demos"""
    print("\n" + "┌" + "─"*68 + "┐")
    print("│" + " "*15 + "HIREREADY - COMPLETE SYSTEM DEMO" + " "*21 + "│")
    print("└" + "─"*68 + "┘")
    
    demos = [
        ("CV Upload & PII Redaction", demo_cv_upload),
        ("Intent Classification", demo_intent_classification),
        ("Question Generation", demo_question_generation),
        ("Answer Grading", demo_grading),
        ("RAG Explanations", demo_rag_explanation),
        ("Report Generation", demo_report_generation)
    ]
    
    for name, demo_func in demos:
        try:
            demo_func()
        except Exception as e:
            print(f"\n❌ Error in {name}: {e}\n")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*70)
    print("  DEMO COMPLETE")
    print("="*70)
    print("\nNext Steps:")
    print("  1. Set GEMINI_API_KEY in .env for full functionality")
    print("  2. Run 'python backend/rag/ingest.py' to load knowledge base")
    print("  3. Start API server: 'python backend/main.py'")
    print("  4. Test via Swagger UI: http://localhost:8000/docs\n")


if __name__ == "__main__":
    main()
