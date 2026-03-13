
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

def test_fallback_crash():
    print("Testing Smart Fallback Logic...")
    
    candidate_answer = "Clean code means writing simple, readable, and well-structured code."
    topic = "Clean Code"
    question = "What is Clean Code?"
    
    try:
        print("1. Attempting Imports...")
        from backend.agents.specialist import SpecialistAgent
        from backend.rag.chroma_client import get_chroma_client
        print("   Imports Successful.")
        
        print("2. Getting Chroma Client...")
        client = get_chroma_client()
        print("   Client Retrieved.")
        
        print("3. Initializing SpecialistAgent...")
        specialist = SpecialistAgent(chroma_client=client)
        print("   SpecialistAgent Initialized.")
        
        print("4. Generating Learning Content...")
        learn_content = specialist.generate_learning_content(topic, question, "Software Engineer")
        print(f"   Content Generated: {learn_content.get('explanation')[:50]}...")
        
        rag_explanation = learn_content.get('explanation', '')
        
        print("5. Calculating Heuristic Score...")
        if len(candidate_answer.split()) > 20: 
            base_grade = 6 
        else:
             base_grade = 4
        print(f"   Base Grade: {base_grade}")
        
        print("SUCCESS: Fallback Logic Executed without Crash.")
        
    except Exception as e:
        print(f"CRASH DETECTED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_fallback_crash()
