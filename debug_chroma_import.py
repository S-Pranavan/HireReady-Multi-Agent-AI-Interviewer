
import os
import sys

def test_import():
    print("DEBUG: Starting Import Test")
    
    # 1. Clean Environment
    problematic_keys = ["HOST", "PORT", "SECRET_KEY", "ALGORITHM", "ACCESS_TOKEN_EXPIRE_MINUTES"]
    saved = {}
    print(f"DEBUG: Current Env Keys (host?): {'HOST' in os.environ}")
    
    for k in list(os.environ.keys()):
        if k.upper() in problematic_keys:
            print(f"DEBUG: Deleting {k}")
            saved[k] = os.environ[k]
            del os.environ[k]
            
    # 2. Rename .env
    env_path = os.path.abspath(".env") # Root?
    # Backend .env
    backend_env = os.path.join("backend", ".env")
    renamed = False
    
    if os.path.exists(backend_env):
        print(f"DEBUG: Found {backend_env}, renaming...")
        try:
            os.rename(backend_env, backend_env + ".tmp")
            renamed = True
        except Exception as e:
            print(f"ERROR: Rename failed: {e}")
            
    # 3. Import
    try:
        print("DEBUG: Importing chromadb...")
        import chromadb
        print(f"SUCCESS: Imported chromadb {chromadb.__version__}")
        
        from chromadb.config import Settings
        print("SUCCESS: Imported Settings")
        
        s = Settings()
        print("SUCCESS: Instantiated Settings")
        
    except Exception as e:
        print("CRITICAL IMPORT FAILURE")
        import traceback
        traceback.print_exc()
    finally:
        # Restore
        if renamed:
            os.rename(backend_env + ".tmp", backend_env)
        for k, v in saved.items():
            os.environ[k] = v

if __name__ == "__main__":
    test_import()
