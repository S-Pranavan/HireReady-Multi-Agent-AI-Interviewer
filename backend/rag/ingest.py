"""
Knowledge base ingestion script.
Loads data from CSV and populates ChromaDB.
"""
import csv
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from chroma_client import get_chroma_client


def load_knowledge_from_csv(csv_path: str):
    """
    Load knowledge base from CSV file.
    
    CSV Format: role, level, skill, expectation, common_gap, explanation, learning_resource
    """
    client = get_chroma_client()
    
    # Clear existing data before loading new
    print(f"Clearing existing knowledge base...")
    client.clear_collection()
    
    documents = []
    metadatas = []
    ids = []
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for i, row in enumerate(reader):
                # Create searchable document text
                doc_text = f"""
Role: {row['role']}
Level: {row['level']}
Skill: {row['skill']}
Required Skills: {row.get('required_skills', '')}
Expectation: {row['expectation']}
Common Gap: {row['common_gap']}
Explanation: {row['explanation']}
                """.strip()
                
                documents.append(doc_text)
                
                # Store metadata
                metadatas.append({
                    'role': row['role'].lower().replace(' ', '_'),
                    'level': row['level'].lower().replace(' ', '_').replace('-', '_'),
                    'skill': row['skill'],
                    'required_skills': row.get('required_skills', ''),
                    'expectation': row['expectation'],
                    'common_gap': row['common_gap'],
                    'explanation': row['explanation'],
                    'learning_resource': row['learning_resource']
                })
                
                ids.append(f"doc_{i}")
        
        # Add to ChromaDB
        print(f"Loading {len(documents)} documents into ChromaDB...")
        client.add_documents(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        print("✓ Knowledge base loaded successfully!")
        
    except FileNotFoundError:
        print(f"Error: File {csv_path} not found")
    except Exception as e:
        print(f"Error loading knowledge base: {e}")


def test_query():
    """Test the knowledge base with sample queries"""
    from chroma_client import query_knowledge
    
    print("\n" + "="*60)
    print("Testing Knowledge Base Queries")
    print("="*60)
    
    # Test 1: Query for backend API design
    print("\nTest 1: Backend API Design")
    results = query_knowledge("API design best practices", role="backend_engineer", n_results=2)
    for result in results:
        print(f"\nSkill: {result['metadata'].get('skill', 'N/A')}")
        print(f"Explanation: {result['metadata'].get('explanation', 'N/A')[:100]}...")
    
    # Test 2: Query for frontend React
    print("\n" + "-"*60)
    print("\nTest 2: Frontend React")
    results = query_knowledge("React hooks", role="frontend_engineer", n_results=2)
    for result in results:
        print(f"\nSkill: {result['metadata'].get('skill', 'N/A')}")
        print(f"Resource: {result['metadata'].get('learning_resource', 'N/A')[:80]}...")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    # Default CSV path
    csv_path = os.path.join(
        os.path.dirname(__file__),
        "..",
        "..",
        "data",
        "rag_knowledge.csv"
    )
    
    if len(sys.argv) > 1:
        csv_path = sys.argv[1]
    
    print(f"Loading knowledge from: {csv_path}")
    load_knowledge_from_csv(csv_path)
    
    # Run test queries
    test_query()
