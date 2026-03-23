"""
Quick Start Script for AI Data Analyst Platform
Run this to verify your setup
"""

import sys
import subprocess

def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
        return True
    else:
        print(f"❌ Python 3.8+ required. You have {version.major}.{version.minor}")
        return False

def check_dependencies():
    """Check if dependencies are installed"""
    print("\nChecking dependencies...")
    
    required = [
        'streamlit',
        'pandas',
        'plotly',
        'openai',
        'sklearn'
    ]
    
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package} installed")
        except ImportError:
            print(f"❌ {package} not installed")
            missing.append(package)
    
    return len(missing) == 0, missing

def check_env_file():
    """Check if .env file exists"""
    print("\nChecking environment configuration...")
    
    import os
    if os.path.exists('.env'):
        print("✅ .env file found")
        
        # Check if API key is set
        from dotenv import load_dotenv
        load_dotenv()
        
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key and api_key != 'your_openai_api_key_here':
            print("✅ OpenAI API key configured")
            return True
        else:
            print("⚠️  OpenAI API key not configured")
            print("   Edit .env and add your API key")
            return False
    else:
        print("⚠️  .env file not found")
        print("   Run: cp .env.example .env")
        return False

def check_sample_data():
    """Check if sample data exists"""
    print("\nChecking sample data...")
    
    import os
    if os.path.exists('sample_data/sales_data.csv'):
        print("✅ Sample data found")
        return True
    else:
        print("⚠️  Sample data not found")
        return False

def main():
    """Run all checks"""
    print("=" * 60)
    print("AI Data Analyst Platform - Quick Start Check")
    print("=" * 60 + "\n")
    
    # Check Python
    if not check_python_version():
        print("\n❌ Setup incomplete. Please install Python 3.8+")
        return
    
    # Check dependencies
    deps_ok, missing = check_dependencies()
    if not deps_ok:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("   Run: pip install -r requirements.txt")
    
    # Check environment
    env_ok = check_env_file()
    
    # Check sample data
    data_ok = check_sample_data()
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    if deps_ok and env_ok and data_ok:
        print("✅ All checks passed! Ready to run.")
        print("\nNext steps:")
        print("1. Run: streamlit run app.py")
        print("2. Open browser at http://localhost:8501")
        print("3. Upload sample_data/sales_data.csv")
        print("4. Try AI Chat!")
    else:
        print("⚠️  Setup incomplete. Please fix the issues above.")
        print("\nQuick fix:")
        print("1. pip install -r requirements.txt")
        print("2. cp .env.example .env")
        print("3. Edit .env and add your OpenAI API key")

if __name__ == "__main__":
    main()
