"""
Script to initialize and load the RAG knowledge base
Run this once to populate ChromaDB with technical knowledge
"""
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.chroma_client import get_chroma_client

def initialize_knowledge_base():
    """Initialize and load knowledge base from JSON files"""
    print("=" * 60)
    print(" RAG Knowledge Base Initialization")
    print("=" * 60)
    print()
    
    # Get ChromaDB client
    client = get_chroma_client()
    
    # Check if already loaded
    count = client.collection.count()
    if count > 0:
        print(f"✓ Knowledge base already contains {count} entries")
        user_input = input("Reset and reload? (y/N): ")
        if user_input.lower() == 'y':
            print("Clearing existing data...")
            client.clear_collection()
        else:
            print("Keeping existing data")
            return
    
    # Load knowledge
    knowledge_dir = os.path.join(os.path.dirname(__file__), "knowledge")
    print(f"Loading knowledge from: {knowledge_dir}")
    print()
    
    client.load_all_knowledge(knowledge_dir)
    
    print()
    print("=" * 60)
    print(" Knowledge Base Ready!")
    print("=" * 60)
    
    # Test query
    print("\nTest Query: 'How do algorithms work?'")
    results = client.query("How do algorithms work?", n_results=2)
    
    for i, result in enumerate(results, 1):
        metadata = result.get('metadata', {})
        print(f"\n{i}. {metadata.get('concept', 'Unknown')}")
        print(f"   Topic: {metadata.get('topic', 'Unknown')}")
        print(f"   Relevance: {1 - result.get('distance', 1):.2f}")

if _name__ == "__main__":
    initialize_knowledge_base()
