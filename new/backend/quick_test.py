import requests
import json

def test_auth_ping():
    """Test the auth ping endpoint"""
    try:
        response = requests.get("http://localhost:8001/auth/ping")
        print(f"✅ Auth Ping: {response.status_code}")
        if response.status_code == 200:
            print(f"   Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Auth Ping failed: {e}")
        return False

def test_signup():
    """Test signup with new backend"""
    test_user = {
        "email": "test@example.com",
        "password": "testpass123",
        "user_type": "individual"
    }
    
    try:
        response = requests.post("http://localhost:8001/auth/signup", json=test_user)
        print(f"✅ Signup: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Token received: {len(data.get('access_token', ''))} chars")
            return True, data.get('access_token')
        else:
            print(f"   Error: {response.text}")
            return False, None
    except Exception as e:
        print(f"❌ Signup failed: {e}")
        return False, None

if __name__ == "__main__":
    print("🧪 Quick Auth Test")
    print("=" * 30)
    
    if test_auth_ping():
        print("\n📝 Testing signup...")
        success, token = test_signup()
        if success:
            print("✅ Authentication working!")
        else:
            print("❌ Signup failed")
    else:
        print("❌ Server not responding")