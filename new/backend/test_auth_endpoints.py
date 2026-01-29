#!/usr/bin/env python3
"""
Test script to verify authentication endpoints work correctly
"""
import requests
import json

BASE_URL = "http://localhost:8001"

def test_ping():
    """Test the ping endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/auth/ping")
        print(f"✅ Ping: {response.status_code} - {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Ping failed: {e}")
        return False

def test_signup():
    """Test user signup"""
    test_data = {
        "email": "test@example.com",
        "password": "testpassword123",
        "user_type": "individual"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/signup", json=test_data)
        print(f"✅ Signup: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Token: {data.get('access_token', 'Missing')[:20]}...")
            print(f"   User: {data.get('user', {}).get('email', 'Missing')}")
            return True, data.get('access_token')
        else:
            print(f"   Error: {response.text}")
            return False, None
    except Exception as e:
        print(f"❌ Signup failed: {e}")
        return False, None

def test_login():
    """Test user login"""
    test_data = {
        "email": "test@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=test_data)
        print(f"✅ Login: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Token: {data.get('access_token', 'Missing')[:20]}...")
            return True, data.get('access_token')
        else:
            print(f"   Error: {response.text}")
            return False, None
    except Exception as e:
        print(f"❌ Login failed: {e}")
        return False, None

def test_me(token):
    """Test /auth/me endpoint"""
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
        print(f"✅ Me: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   User: {data.get('email', 'Missing')}")
            return True
        else:
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Me failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing FastAPI Authentication Endpoints")
    print("=" * 50)
    
    # Test basic connectivity
    if not test_ping():
        print("❌ Server not responding, exiting...")
        return
    
    print("\n📝 Testing Signup...")
    signup_success, token = test_signup()
    
    print("\n🔑 Testing Login...")
    login_success, login_token = test_login()
    
    # Use signup token if available, otherwise login token
    test_token = token if signup_success else login_token
    
    if test_token:
        print("\n👤 Testing /auth/me...")
        test_me(test_token)
    
    print("\n" + "=" * 50)
    print("✅ Testing complete!")

if __name__ == "__main__":
    main()