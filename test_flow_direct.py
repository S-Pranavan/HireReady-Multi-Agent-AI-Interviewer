"""
Direct test of the interview flow to identify the error
"""
import sys
sys.path.insert(0, 'backend')

from state import InterviewState
from langgraph_flow import get_orchestrator
from schemas import JobRole, ExperienceLevel

print("=" * 60)
print("TESTING INTERVIEW FLOW DIRECTLY")
print("=" * 60)

# Create a test session
session = InterviewState(
    session_id="test123",
    candidate_id="test123", 
    target_role=JobRole.SOFTWARE_ENGINEER,
    experience_level=ExperienceLevel.JUNIOR,
    is_gathering_info=True
)
session.cv_summary = "No CV provided - gathering information"

print("\n1. Creating orchestrator...")
try:
    orchestrator = get_orchestrator()
    print("✓ Orchestrator created successfully")
except Exception as e:
    print(f"✗ Failed to create orchestrator: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n2. Running first step (generate first question)...")
try:
    graph_state = {
        "session": session,
        "user_input": "",
        "current_question": "",
        "current_feedback": "",
        "should_continue": True,
        "report": {}
    }
    
    result = orchestrator.run_step(graph_state)
    print(f"✓ First question generated: {result['current_question'][:100]}...")
    
except Exception as e:
    print(f"✗ Failed to generate question: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n3. Submitting an answer...")
try:
    graph_state["user_input"] = "I have 3 years of programming experience"
    graph_state["session"] = result["session"]
    
    result2 = orchestrator.run_step(graph_state)
    print(f"✓ Answer processed successfully")
    print(f"  Feedback: {result2['current_feedback'][:100]}...")
    if result2['current_question']:
        print(f"  Next question: {result2['current_question'][:100]}...")
    
except Exception as e:
    print(f"✗ Failed to process answer: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("✓ ALL TESTS PASSED!")
print("=" * 60)
