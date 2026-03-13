"""
Simple setup and installation script.
"""
import subprocess
import sys
import os


def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")


def run_command(command, description):
    """Run a shell command"""
    print(f"→ {description}...")
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )
        print(f"✓ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed:")
        print(e.stderr)
        return False


def main():
    """Main setup workflow"""
    print_header("HireReady Setup Script")
    
    # Check Python version
    if sys.version_info < (3, 9):
        print("❌ Python 3.9+ required")
        print(f"Current version: {sys.version}")
        sys.exit(1)
    
    print(f"✓ Python version: {sys.version.split()[0]}")
    
    # Check if in virtual environment
    if not hasattr(sys, 'real_prefix') and sys.base_prefix == sys.prefix:
        print("\n⚠️  Warning: Not in a virtual environment")
        print("   It's recommended to create one:")
        print("   python -m venv venv")
        print("   venv\\Scripts\\activate  (Windows)")
        print("   source venv/bin/activate  (Linux/Mac)\n")
        
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(0)
    
    print_header("Installing Dependencies")
    
    # Install requirements
    if not run_command(
        f"{sys.executable} -m pip install -r requirements.txt",
        "Installing Python packages"
    ):
        print("\n❌ Installation failed. Please check the error above.")
        sys.exit(1)
    
    print_header("Setting Up Environment")
    
    # Check for .env file
    if not os.path.exists(".env"):
        print("→ Creating .env file from template...")
        try:
            with open(".env.template", "r") as template:
                with open(".env", "w") as env_file:
                    env_file.write(template.read())
            print("✓ .env file created")
            print("\n⚠️  IMPORTANT: Edit .env and add your GEMINI_API_KEY")
            print("   Get it from: https://makersuite.google.com/app/apikey\n")
        except Exception as e:
            print(f"✗ Failed to create .env: {e}")
    else:
        print("✓ .env file already exists")
    
    print_header("Loading Knowledge Base")
    
    # Run ingestion script
    if not run_command(
        f"{sys.executable} backend/rag/ingest.py",
        "Loading RAG knowledge base into ChromaDB"
    ):
        print("\n⚠️  Knowledge base ingestion failed")
        print("   You can run it manually later:")
        print("   python backend/rag/ingest.py")
    
    print_header("Setup Complete!")
    
    print("""
✅ HireReady is ready to use!

Next steps:
1. Edit .env and add your GEMINI_API_KEY
2. Start the server:
   cd backend
   python main.py

3. Access the API:
   - Server: http://localhost:8000
   - Docs: http://localhost:8000/docs

4. Run tests:
   python backend/tests/test_pii_redactor.py
""")


if __name__ == "__main__":
    main()
