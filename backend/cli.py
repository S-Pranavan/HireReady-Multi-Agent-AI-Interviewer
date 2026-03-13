"""
CLI tool for quick interactions with HireReady.
Useful for testing without running the full API server.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from agents import PlannerAgent, InterviewerAgent, SpecialistAgent
from schemas import JobRole, ExperienceLevel
from pii_redactor import redact_pii


def interactive_classifier():
    """Interactive intent classification"""
    print("\n" + "="*60)
    print("  Intent Classifier - Type messages to classify")
    print("  (Type 'quit' to exit)")
    print("="*60 + "\n")
    
    planner = PlannerAgent()
    
    while True:
        user_input = input("You: ").strip()
        
        if not user_input:
            continue
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            break
        
        intent, confidence = planner.classify_intent(user_input)
        print(f"→ Intent: {intent.value.upper()} (confidence: {confidence:.0%})\n")


def generate_questions():
    """Generate sample questions"""
    print("\n" + "="*60)
    print("  Question Generator")
    print("="*60 + "\n")
    
    try:
        interviewer = InterviewerAgent()
        
        print("Available roles:")
        for i, role in enumerate(JobRole, 1):
            print(f"  {i}. {role.value.replace('_', ' ').title()}")
        
        role_choice = input("\nSelect role (1-8) [default: 1]: ").strip() or "1"
        role = list(JobRole)[int(role_choice) - 1]
        
        print("\nLevels: 1=Intern, 2=Junior, 3=Mid-Level, 4=Senior")
        level_choice = input("Select level (1-4) [default: 2]: ").strip() or "2"
        level = list(ExperienceLevel)[int(level_choice) - 1]
        
        topic = input("\nEnter topic (e.g., 'API Design', 'Python'): ").strip() or "general programming"
        
        print(f"\nGenerating question for {role.value} ({level.value})...\n")
        
        question = interviewer.generate_question(
            role=role,
            experience_level=level,
            topic=topic,
            difficulty="medium"
        )
        
        print(f"Q: {question}\n")
    
    except ValueError as e:
        print(f"\n❌ Error: {e}")
        print("Set GEMINI_API_KEY in .env file\n")
    except Exception as e:
        print(f"\n❌ Error: {e}\n")


def test_pii_redaction():
    """Test PII redaction interactively"""
    print("\n" + "="*60)
    print("  PII Redactor - Test your text")
    print("="*60 + "\n")
    
    print("Paste text (press Enter twice when done):")
    lines = []
    while True:
        line = input()
        if not line and lines:
            break
        lines.append(line)
    
    text = "\n".join(lines)
    
    if not text.strip():
        print("No text provided.")
        return
    
    print("\nOriginal:")
    print(text)
    
    redacted = redact_pii(text)
    
    print("\nRedacted:")
    print(redacted)
    print()


def query_rag():
    """Query the RAG knowledge base"""
    print("\n" + "="*60)
    print("  RAG Knowledge Base Query")
    print("="*60 + "\n")
    
    try:
        from rag import query_knowledge
        
        query = input("Enter your question: ").strip()
        
        if not query:
            print("No query provided.")
            return
        
        print(f"\nSearching for: '{query}'...\n")
        
        results = query_knowledge(query, n_results=3)
        
        if not results:
            print("No results found. Make sure the knowledge base is loaded.")
            print("Run: python backend/rag/ingest.py\n")
            return
        
        for i, result in enumerate(results, 1):
            metadata = result.get('metadata', {})
            print(f"{i}. Skill: {metadata.get('skill', 'N/A')}")
            print(f"   Role: {metadata.get('role', 'N/A')}")
            print(f"   Explanation: {metadata.get('explanation', 'N/A')[:150]}...")
            print(f"   Resource: {metadata.get('learning_resource', 'N/A')[:80]}...")
            print()
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure ChromaDB is set up and knowledge base is loaded.\n")


def main_menu():
    """Main CLI menu"""
    while True:
        print("\n" + "┌" + "─"*58 + "┐")
        print("│" + " "*15 + "HIREREADY CLI TOOLS" + " "*24 + "│")
        print("└" + "─"*58 + "┘")
        print("\n1. Intent Classifier (test planner)")
        print("2. Question Generator (requires API key)")
        print("3. PII Redactor Test")
        print("4. Query RAG Knowledge Base")
        print("5. Exit")
        
        choice = input("\nSelect option (1-5): ").strip()
        
        if choice == '1':
            interactive_classifier()
        elif choice == '2':
            generate_questions()
        elif choice == '3':
            test_pii_redaction()
        elif choice == '4':
            query_rag()
        elif choice == '5':
            print("\nGoodbye!\n")
            break
        else:
            print("\nInvalid choice. Please select 1-5.")


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Goodbye!\n")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")
        import traceback
        traceback.print_exc()
