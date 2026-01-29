#!/usr/bin/env python3
"""
Startup verification script for FastAPI backend
"""
import os
import sys

def check_environment():
    """Check if environment is properly configured"""
    print("🔍 Checking Environment Configuration...")
    
    # Check if .env file exists
    env_file = ".env"
    if not os.path.exists(env_file):
        print("⚠️  No .env file found, creating from template...")
        if os.path.exists(".env.example"):
            with open(".env.example", "r") as src, open(".env", "w") as dst:
                dst.write(src.read())
            print("✅ Created .env file from template")
        else:
            print("❌ No .env.example template found")
            return False
    
    # Check JWT secret
    from dotenv import load_dotenv
    load_dotenv()
    
    jwt_secret = os.getenv("JWT_SECRET_KEY", "")
    if jwt_secret == "your-secret-key-change-in-production-use-256-bit-key":
        print("⚠️  Using default JWT secret (update for production)")
    elif jwt_secret:
        print("✅ JWT secret configured")
    else:
        print("❌ JWT secret not set")
    
    # Check MongoDB URI
    mongo_uri = os.getenv("MONGODB_URI", "")
    if mongo_uri:
        print(f"✅ MongoDB URI configured: {mongo_uri}")
    else:
        print("❌ MongoDB URI not set")
    
    return True

def check_dependencies():
    """Check if all required packages are installed"""
    print("\n📦 Checking Dependencies...")
    
    required_packages = [
        "fastapi",
        "uvicorn", 
        "pydantic",
        "passlib",
        "pyjwt",
        "motor",
        "beanie"
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - MISSING")
            missing.append(package)
    
    if missing:
        print(f"\n❌ Install missing packages: pip install {' '.join(missing)}")
        return False
    
    return True

def check_imports():
    """Check if all local imports work"""
    print("\n🔍 Checking Local Imports...")
    
    try:
        from models import UserInput, AnalysisResult
        print("✅ models")
    except ImportError as e:
        print(f"❌ models: {e}")
        return False
    
    try:
        from calculator import calculate_emissions
        print("✅ calculator")
    except ImportError as e:
        print(f"❌ calculator: {e}")
        return False
    
    try:
        from auth import hash_password, verify_password
        print("✅ auth")
    except ImportError as e:
        print(f"❌ auth: {e}")
        return False
    
    try:
        from database import connect_to_mongo
        print("✅ database")
    except ImportError as e:
        print(f"❌ database: {e}")
        return False
    
    try:
        from db_models import User, UserCreate
        print("✅ db_models")
    except ImportError as e:
        print(f"❌ db_models: {e}")
        return False
    
    return True

def main():
    """Run all checks"""
    print("🚀 FastAPI Backend Startup Check")
    print("=" * 40)
    
    all_good = True
    
    if not check_environment():
        all_good = False
    
    if not check_dependencies():
        all_good = False
    
    if not check_imports():
        all_good = False
    
    print("\n" + "=" * 40)
    
    if all_good:
        print("✅ All checks passed! Ready to start server.")
        print("\nTo start server:")
        print("   uvicorn main:app --host 0.0.0.0 --port 8001 --reload")
        print("\nTo test endpoints:")
        print("   python test_auth_endpoints.py")
    else:
        print("❌ Some checks failed. Please fix issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()