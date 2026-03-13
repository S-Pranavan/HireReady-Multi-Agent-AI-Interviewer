
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from backend.rag.chroma_client import get_chroma_client
from backend.agents.specialist import SpecialistAgent

def test_rag_retrieval():
    print("Initializing Chroma Client...")
    client = get_chroma_client()
    agent = SpecialistAgent(chroma_client=client)
    
    topic = "Unit Testing"
    print(f"\nQuerying for '{topic}'...")
    
    try:
        # Direct query test
        results = client.query(query_text=topic, n_results=1)
        if results:
            print(f"RAG Found: {len(results)} results")
            print(f"Metadata: {results[0]['metadata']}")
        else:
            print("RAG returned NO results.")
            
        # Agent method test
        print("\nTesting Agent.generate_learning_content...")
        content = agent.generate_learning_content(topic, "What is Unit Testing?", "Software Engineer")
        print(f"Explanation provided: {content.get('explanation')[:100]}...")
        
        if "important concept" in content.get('explanation') and "important concept" not in results[0]['metadata']['explanation']:
             print("FAIL: Agent used Generic Fallback despite RAG data?")
        else:
             print("SUCCESS: Agent used RAG/AI content.")
             
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_rag_retrieval()
