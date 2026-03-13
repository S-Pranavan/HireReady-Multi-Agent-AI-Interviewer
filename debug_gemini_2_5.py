
import google.generativeai as genai
import os
import sys

# Add backend to path to get config
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))
try:
    from config import GEMINI_API_KEY
except ImportError:
    pass

def test_gemini_2_5_grading():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        try:
            with open("backend/config.py", "r") as f:
                for line in f:
                    if "GEMINI_API_KEY" in line and "=" in line:
                        part = line.split("=")[1].strip().strip('"').strip("'")
                        if "os.getenv" not in part:
                            api_key = part
                            break
        except:
            pass
            
    if not api_key:
        print("Could not find GEMINI_API_KEY")
        return

    print(f"Using Key: ...{api_key[-4:]}")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    question = "What is Clean Code?"
    candidate_answer = "Clean code means writing simple, readable, and well-structured code that is easy for others to understand and maintain, while refactoring is improving that structure without changing what the code does. For example, renaming unclear variables and breaking a large function into smaller, focused functions makes the code cleaner and easier to modify later."
    
    prompt = f"""You are a technical interviewer grading a candidate's answer on a 0-10 scale.

Question: {question}

Candidate's Answer: {candidate_answer}

Grading Criteria (0-10 scale):
1. **Accuracy (40% - max 4 points)**: Is the information technically correct?
2. **Depth (30% - max 3 points)**: Does the answer show deep understanding?
3. **Relevance (30% - max 3 points)**: Is the answer directly addressing the question?

Format your response EXACTLY as:
ACCURACY: [0-4]
DEPTH: [0-3]
RELEVANCE: [0-3]
TOTAL: [0-10]
FEEDBACK: [2-3 sentences explaining the concept and what a correct answer should include]
REAL_WORLD_EXAMPLE: [1-2 sentences showing industry use case]
RESOURCES: [topic 1], [topic 2] (or "None" if score >= 8)"""

    print("\n--- Sending Prompt to gemini-2.5-flash ---")
    try:
        response = model.generate_content(prompt)
        print("--- Response Received ---")
        print(response.text)
        print("-------------------------")
        
        # Test Parsing Logic
        text = response.text
        import re
        acc_match = re.search(r"ACCURACY:\s*(\d)", text, re.IGNORECASE)
        depth_match = re.search(r"DEPTH:\s*(\d)", text, re.IGNORECASE)
        rel_match = re.search(r"RELEVANCE:\s*(\d)", text, re.IGNORECASE)
        total_match = re.search(r"TOTAL:\s*(\d+)", text, re.IGNORECASE)
        
        parsed_ok = all([acc_match, depth_match, rel_match, total_match])
        if parsed_ok:
            print(f"PARSING SUCCESS: Total Score {total_match.group(1)}")
        else:
            print("PARSING FAIL: regex could not find all fields.")
            
    except Exception as e:
        print(f"API CALL FAILED: {e}")

if __name__ == "__main__":
    test_gemini_2_5_grading()
