#!/usr/bin/env python
"""Simple test to verify backend can start"""
import sys
import os

print("=" * 50)
print("BACKEND DIAGNOSTIC TEST")
print("=" * 50)

# Test 1: Python version
print(f"\n1. Python Version: {sys.version}")

# Test 2: Check if in correct directory
print(f"\n2. Current Directory: {os.getcwd()}")
print(f"   Files present: {os.listdir('.')}")

# Test 3: Try importing dependencies
print("\n3. Testing imports...")
try:
    import fastapi
    print("   ✓ fastapi imported successfully")
except ImportError as e:
    print(f"   ✗ fastapi FAILED: {e}")
    
try:
    import uvicorn
    print("   ✓ uvicorn imported successfully")
except ImportError as e:
    print(f"   ✗ uvicorn FAILED: {e}")

try:
    from dotenv import load_dotenv
    print("   ✓ python-dotenv imported successfully")
except ImportError as e:
    print(f"   ✗ python-dotenv FAILED: {e}")

try:
    import google.generativeai
    print("   ✓ google-generativeai imported successfully")
except ImportError as e:
    print(f"   ✗ google-generativeai FAILED: {e}")

# Test 4: Try importing local modules
print("\n4. Testing local modules...")
try:
    from models import UserInput, AnalysisResult
    print("   ✓ models.py imported successfully")
except Exception as e:
    print(f"   ✗ models.py FAILED: {e}")

try:
    from calculator import calculate_emissions
    print("   ✓ calculator.py imported successfully")
except Exception as e:
    print(f"   ✗ calculator.py FAILED: {e}")

# Test 5: Try loading .env
print("\n5. Testing .env file...")
try:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        print(f"   ✓ GEMINI_API_KEY loaded (length: {len(api_key)})")
    else:
        print("   ✗ GEMINI_API_KEY not found in .env")
except Exception as e:
    print(f"   ✗ .env loading FAILED: {e}")

print("\n" + "=" * 50)
print("If all tests pass, try running:")
print("uvicorn main:app --reload --host 0.0.0.0 --port 8001")
print("=" * 50)
