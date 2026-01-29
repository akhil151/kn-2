#!/usr/bin/env python3
"""
Test script to validate backend endpoints and CORS functionality.
"""
import requests
import json

BASE_URL = "http://localhost:8001"

def test_endpoint(method, endpoint, data=None, headers=None):
    """Test an endpoint and return results"""
    url = f"{BASE_URL}{endpoint}"
    
    if headers is None:
        headers = {}
    
    # Add CORS headers from frontend origin
    headers.update({
        'Origin': 'http://localhost:5175',
        'Content-Type': 'application/json'
    })
    
    try:
        if method == 'GET':
            response = requests.get(url, headers=headers, timeout=10)
        elif method == 'POST':
            response = requests.post(url, json=data, headers=headers, timeout=10)
        elif method == 'OPTIONS':
            response = requests.options(url, headers=headers, timeout=10)
        
        print(f"✅ {method} {endpoint}")
        print(f"   Status: {response.status_code}")
        print(f"   CORS Headers: {response.headers.get('Access-Control-Allow-Origin', 'Missing')}")
        if response.headers.get('Access-Control-Allow-Credentials'):
            print(f"   Allow Credentials: {response.headers.get('Access-Control-Allow-Credentials')}")
        
        if response.status_code == 200:
            try:
                print(f"   Response: {response.json()}")
            except:
                print(f"   Response: {response.text[:100]}...")
        print()
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"❌ {method} {endpoint} - ERROR: {str(e)}")
        return False

def main():
    print("🧪 Testing FastAPI Backend Endpoints\n")
    print("=" * 50)
    
    # Test basic endpoints
    print("1. Testing Basic Endpoints:")
    test_endpoint('GET', '/')
    test_endpoint('GET', '/health')
    test_endpoint('GET', '/auth/ping')
    
    # Test OPTIONS requests (CORS preflight)
    print("2. Testing CORS Preflight (OPTIONS):")
    test_endpoint('OPTIONS', '/calculate')
    test_endpoint('OPTIONS', '/actions/progress')
    test_endpoint('OPTIONS', '/auth/signup')
    
    # Test application endpoints without auth
    print("3. Testing Application Endpoints (No Auth):")
    
    # Test calculate endpoint
    calc_data = {
        "electricity_kwh": 100,
        "electricity_cost": 500,
        "ac_hours": 8,
        "transport_mode": "private",
        "waste_type": "mixed",
        "city": "Mumbai",
        "weekly_distance_km": 50,
        "uses_solar": False
    }
    test_endpoint('POST', '/calculate', data=calc_data)
    
    # Test progress endpoint
    test_endpoint('GET', '/actions/progress')
    
    # Test auth endpoints
    print("4. Testing Auth Endpoints:")
    signup_data = {
        "email": "test@example.com",
        "password": "testpassword123",
        "user_type": "individual"
    }
    test_endpoint('POST', '/auth/signup', data=signup_data)

if __name__ == "__main__":
    main()