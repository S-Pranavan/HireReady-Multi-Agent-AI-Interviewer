"""
ChromaDB Client for RAG Knowledge Base.
"""
# Compatibility patch for Pydantic V2 and older ChromaDB
try:
    import pydantic
    try:
        from pydantic_settings import BaseSettings
        # Pydantic V2 uses a getattr hook that raises errors for BaseSettings
        # We must inject it directly into the module dict to bypass this
        pydantic.__dict__["BaseSettings"] = BaseSettings
    except ImportError:
        pass
except ImportError:
    pass

except ImportError:
    pass

import os
import shutil

# GUARD: Rename .env AND Clean os.environ BEFORE importing chromadb
_env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
_backup_path = _env_path + ".tmp"
_renamed = False
_saved_env = {}
_problematic_keys = ["HOST", "PORT", "SECRET_KEY", "ALGORITHM", "ACCESS_TOKEN_EXPIRE_MINUTES"]

print(f"DEBUG: Pre-Import Guard checking {_env_path}")
if os.path.exists(_env_path):
    try:
        os.rename(_env_path, _backup_path)
        _renamed = True
        print("DEBUG: .env renamed for import safety.")
    except Exception as e:
        print(f"Warning: Could not hide .env for import: {e}")

# Clean os.environ
print(f"DEBUG: Cleaning os.environ before import. Keys: {list(os.environ.keys())[:5]}...")
for k in list(os.environ.keys()):
    if k.upper() in _problematic_keys:
        print(f"DEBUG: Temporarily removing {k} from env")
        _saved_env[k] = os.environ[k]
        del os.environ[k]

try:
    print("DEBUG: Attempting to import chromadb...")
    import chromadb
    from chromadb.config import Settings
    print(f"DEBUG: chromadb imported successfully. Version: {chromadb.__version__}")
except Exception as e:
    import traceback
    traceback.print_exc()
    print(f"CRITICAL: Error importing chromadb: {e}")
    chromadb = None
    Settings = None
finally:
    # Restore .env
    if _renamed and os.path.exists(_backup_path):
        try:
            os.rename(_backup_path, _env_path)
            print("DEBUG: .env restored after import.")
        except Exception as e:
            print(f"Warning: Could not restore .env after import: {e}")
    
    # Restore os.environ
    for k, v in _saved_env.items():
        os.environ[k] = v
    print("DEBUG: os.environ restored.")

# (Import block replaced above)

# ... (Aggressive Pydantic Patch continues below)

# AGGRESSIVE PATCH: Configure Pydantic to ignore extra fields globally for Settings
# This is required because Pydantic V2 validates all env vars against the model, 
# and we have unrelated vars (HOST, PORT) in .env.
try:
    if hasattr(Settings, 'model_config'):
        # Pydantic V2
        Settings.model_config['extra'] = 'ignore' 
        # Also need to force it for instances if possible
    
    if hasattr(Settings, 'Config'):
         # Pydantic V1 style
        Settings.Config.extra = 'ignore'

    # Monkeypatch the class itself to have the config
    class PatchedSettings(Settings):
        model_config = {'extra': 'ignore'}
        class Config:
             extra = 'ignore'

    # If we can't patch the class, we wrap the instantiation
except Exception as e:
    print(f"Warning: Could not patch Chroma Settings: {e}")

from typing import List, Dict, Optional
from config import CHROMA_PATH, CHROMA_COLLECTION_NAME
import google.generativeai as genai
from config import GEMINI_API_KEY



class EnvironmentCleaner:
    """Context manager to temporarily remove confusing env vars."""
    def __init__(self, keys_to_remove):
        self.keys = keys_to_remove
        self.saved = {}

    def __enter__(self):
        import os
        self.saved = {}
        target_keys = {k.upper() for k in self.keys}
        
        # Iterate over a copy of keys since we are deleting
        print(f"DEBUG: Cleaning environment. Current keys: {list(os.environ.keys())[:5]}...")
        cleaned_count = 0
        for env_key in list(os.environ.keys()):
            if env_key.upper() in target_keys:
                print(f"DEBUG: Removing {env_key}")
                self.saved[env_key] = os.environ[env_key]
                del os.environ[env_key]
                cleaned_count += 1
        print(f"DEBUG: Cleaned {cleaned_count} keys.")

    def __exit__(self, exc_type, exc_val, exc_tb):
        import os
        for key, val in self.saved.items():
            os.environ[key] = val

class DotEnvGuard:
    """Context manager to temporarily hide .env file."""
    def __init__(self):
        import os
        self.env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
        self.backup_path = self.env_path + ".tmp"
        self.renamed = False

    def __enter__(self):
        import os
        print(f"DEBUG: Guarding .env at {self.env_path}")
        if os.path.exists(self.env_path):
            try:
                os.rename(self.env_path, self.backup_path)
                self.renamed = True
                print("DEBUG: .env renamed successfully.")
            except Exception as e:
                print(f"Warning: Could not hide .env file: {e}")
        else:
             print("DEBUG: .env file not found.")

    def __exit__(self, exc_type, exc_val, exc_tb):
        import os
        if self.renamed and os.path.exists(self.backup_path):
            try:
                os.rename(self.backup_path, self.env_path)
            except Exception as e:
                print(f"Warning: Could not restore .env file: {e}")

class ChromaClient:
    """
    Manages ChromaDB vector database for knowledge retrieval.
    """
    
    def __init__(self, persist_directory: str = CHROMA_PATH):
        """Initialize ChromaDB client"""
        # List of env vars that trigger Pydantic 'Example inputs not permitted' error in Chroma
        problematic_keys = ["HOST", "PORT", "SECRET_KEY", "ALGORITHM", "ACCESS_TOKEN_EXPIRE_MINUTES"]
        
        try:
            with EnvironmentCleaner(problematic_keys), DotEnvGuard():
                # Try new API (0.4.x+)
                # Pass None to _env_file to prevent loading from .env
                self.client = chromadb.PersistentClient(
                    path=persist_directory,
                    settings=Settings(
                        anonymized_telemetry=False, 
                        allow_reset=True,
                        _env_file=None
                    )
                )
        except Exception as e:
            print(f"Chroma init error: {e}. Trying fallback...")
            # If standard init fails, try basic client
            try:
                with EnvironmentCleaner(problematic_keys), DotEnvGuard():
                   self.client = chromadb.Client(
                       Settings(
                           chroma_db_impl="duckdb+parquet",
                           persist_directory=persist_directory,
                           anonymized_telemetry=False,
                           _env_file=None
                       )
                   )
            except Exception as e2:
                print(f"Critical ChromaDB failure: {e2}")
                self.client = None
                self.collection = None
                return
        
        # Configure Gemini for embeddings
        if GEMINI_API_KEY:
            genai.configure(api_key=GEMINI_API_KEY)
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=CHROMA_COLLECTION_NAME,
            metadata={"description": "Job expectations and learning resources"}
        )
    
    def add_documents(
        self,
        documents: List[str],
        metadatas: List[Dict],
        ids: List[str]
    ):
        """
        Add documents to the collection.
        
        Args:
            documents: List of text documents
            metadatas: List of metadata dicts
            ids: List of unique IDs
        """
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
    
    def query(
        self,
        query_text: str,
        n_results: int = 3,
        where: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Query the knowledge base.
        
        Args:
            query_text: Search query
            n_results: Number of results to return
            where: Optional metadata filters
            
        Returns:
            List of matching documents with metadata
        """
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results,
            where=where
        )
        
        # Format results
        # Format results
        formatted_results = []
        if results and results.get('documents') and len(results['documents']) > 0:
            documents = results['documents'][0]
            metadatas = results['metadatas'][0] if results.get('metadatas') else []
            distances = results['distances'][0] if results.get('distances') else []
            
            for i in range(len(documents)):
                formatted_results.append({
                    'document': documents[i],
                    'metadata': metadatas[i] if i < len(metadatas) else {},
                    'distance': distances[i] if i < len(distances) else 0
                })
        
        return formatted_results
    
    def clear_collection(self):
        """Delete all documents from collection"""
        self.client.delete_collection(CHROMA_COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(
            name=CHROMA_COLLECTION_NAME
        )
    
    def load_knowledge_from_json(self, json_file_path: str):
        """Load knowledge entries from a JSON file into ChromaDB"""
        import json
        
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        documents = []
        metadatas = []
        ids = []
        
        for item in data:
            # Combine fields for semantic search
            combined_text = f"{item['explanation']} {item['real_world_example']}"
            documents.append(combined_text)
            
            metadatas.append({
                'topic': item['topic'],
                'concept': item['concept'],
                'explanation': item['explanation'],
                'example': item['real_world_example'],
                'code_example': item.get('code_example', ''),
                'resources': json.dumps(item.get('resources', [])),
                'key_concepts': json.dumps(item.get('key_concepts', []))
            })
            
            ids.append(f"{item['topic']}_{item['concept'].replace(' ', '_')}")
        
        if documents:
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            print(f"✓ Loaded {len(documents)} entries from {os.path.basename(json_file_path)}")
    
    def load_all_knowledge(self, knowledge_dir):
        """Load all JSON files from knowledge directory"""
        import os
        
        if not os.path.exists(knowledge_dir):
            print(f"Knowledge directory not found: {knowledge_dir}")
            return
        
        for filename in os.listdir(knowledge_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(knowledge_dir, filename)
                try:
                    self.load_knowledge_from_json(filepath)
                except Exception as e:
                    print(f"Error loading {filename}: {e}")
        
        count = self.collection.count()
        print(f"Total knowledge entries: {count}")


# Global instance
_chroma_client = None

def get_chroma_client() -> ChromaClient:
    """Get or create global ChromaDB client"""
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = ChromaClient()
    return _chroma_client


def query_knowledge(
    query: str,
    role: Optional[str] = None,
    level: Optional[str] = None,
    n_results: int = 3
) -> List[Dict]:
    """
    Query knowledge base with optional filters.
    
    Args:
        query: Search query
        role: Optional role filter
        level: Optional experience level filter
        n_results: Number of results
        
    Returns:
        List of matching knowledge entries
    """
    client = get_chroma_client()
    
    where_filter = {}
    if role:
        where_filter['role'] = role
    if level:
        where_filter['level'] = level
    
    results = client.query(
        query_text=query,
        n_results=n_results,
        where=where_filter if where_filter else None
    )
    
    return results


def get_resources_for_topics(
    topics: List[str],
    role: str,
    level: str
) -> List[Dict]:
    """
    Get learning resources for specific topics.
    
    Args:
        topics: List of topics
        role: Job role
        level: Experience level
        
    Returns:
        List of learning resources
    """
    resources = []
    client = get_chroma_client()
    
    for topic in topics:
        results = client.query(
            query_text=topic,
            n_results=2,
            where={'role': role}
        )
        
        for result in results:
            metadata = result.get('metadata', {})
            if 'learning_resource' in metadata:
                resources.append({
                    'topic': topic,
                    'title': f"Learn {metadata.get('skill', topic)}",
                    'url': metadata.get('learning_resource', ''),
                    'description': metadata.get('explanation', ''),
                    'priority': 'high' if metadata.get('level') == level else 'medium'
                })
    
    return resources
