
import google.generativeai as genai
import os
import sys

# Add backend to path to get config
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))
try:
    from config import GEMINI_API_KEY
except ImportError:
    pass

def test_models():
    # Load env var if config failed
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

    genai.configure(api_key=api_key)
    
    models_to_test = ["gemini-1.5-flash", "gemini-2.0-flash-exp", "gemini-2.5-flash"]
    
    print(f"Testing models with key ending in ...{api_key[-4:]}")
    
    for model_name in models_to_test:
        print(f"\n--- Testing {model_name} ---")
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content("Hello, suggest a color.")
            print(f"SUCCESS: {response.text.strip()}")
        except Exception as e:
            print(f"FAIL: {e}")

if __name__ == "__main__":
    test_models()
