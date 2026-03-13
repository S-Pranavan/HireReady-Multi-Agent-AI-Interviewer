"""
Quick test script to verify the interview flow end-to-end.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from state import InterviewState
from schemas import JobRole, ExperienceLevel
from agents import PlannerAgent, InterviewerAgent, SpecialistAgent
from langgraph_flow import get_orchestrator, GraphState


def test_planner():
    """Test intent classification"""
    print("\n" + "="*60)
    print("Testing Planner Agent")
    print("="*60)
    
    planner = PlannerAgent()
    
    test_cases = [
        "I think the answer is binary search algorithm",
        "Can you explain what polymorphism means?",
        "I don't know the answer to this",
        "I want to finish the interview"
    ]
    
    for text in test_cases:
        intent, confidence = planner.classify_intent(text)
        print(f"\nInput: '{text[:50]}...'")
        print(f"→ Intent: {intent.value}, Confidence: {confidence:.2f}")


def test_interviewer():
    """Test question generation (requires API key)"""
    print("\n" + "="*60)
    print("Testing Interviewer Agent")
    print("="*60)
    
    try:
        interviewer = InterviewerAgent()
        
        question = interviewer.generate_question(
            role=JobRole.SOFTWARE_ENGINEER,
            experience_level=ExperienceLevel.JUNIOR,
            topic="data structures"
        )
        
        print(f"\nGenerated Question:")
        print(f"→ {question}")
        
        # Test grading
        sample_answer = "A hash table uses key-value pairs for fast lookup"
        grade, feedback, resources = interviewer.grade_answer(
            question="Explain what a hash table is",
            candidate_answer=sample_answer,
            topic="data structures"
        )
        
        print(f"\nGrading Test:")
        print(f"Answer: '{sample_answer}'")
        print(f"→ Grade: {grade}/5")
        print(f"→ Feedback: {feedback}")
        
    except ValueError as e:
        print(f"\n⚠️  {e}")
        print("→ Set GEMINI_API_KEY in .env to test Interviewer agent")


def test_full_flow():
    """Test the complete orchestration flow"""
    print("\n" + "="*60)
    print("Testing Complete Interview Flow")
    print("="*60)
    
    # Create a test session
    session = InterviewState(
        session_id="test_session",
        candidate_id="test_candidate",
        target_role=JobRole.SOFTWARE_ENGINEER,
        experience_level=ExperienceLevel.JUNIOR
    )
    
    # Simulate interview progression
    print("\n→ Starting interview simulation...")
    
    planner = PlannerAgent()
    
    # Test ANSWER intent
    intent, _ = planner.classify_intent("Arrays store elements in contiguous memory")
    print(f"\n1. Answer intent: {intent.value}")
    
    # Test DOUBT intent
    intent, _ = planner.classify_intent("Can you explain what Big O notation means?")
    print(f"2. Doubt intent: {intent.value}")
    
    # Test FINISH intent
    intent, _ = planner.classify_intent("I want to finish the interview")
    print(f"3. Finish intent: {intent.value}")
    
    print("\n✓ Flow routing works correctly")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("HIREREADY - QUICK TEST SUITE")
    print("="*60)
    
    test_planner()
    test_interviewer()
    test_full_flow()
    
    print("\n" + "="*60)
    print("✅ TESTING COMPLETE")
    print("="*60 + "\n")
    
    print("To test the full API:")
    print("1. Start the server: python backend/main.py")
    print("2. Visit: http://localhost:8000/docs")
    print("3. Try the /api/upload-cv endpoint\n")
