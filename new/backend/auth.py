"""
Authentication utilities
"""
import os
import jwt
from datetime import datetime, timedelta
from typing import Optional
from passlib.context import CryptContext
from fastapi import HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from db_models import User

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# HTTP Bearer token
security = HTTPBearer()

def hash_password(password: str) -> str:
    """Hash a password with error handling"""
    try:
        if not password or len(password) < 6:
            raise ValueError("Password must be at least 6 characters")
        return pwd_context.hash(password)
    except Exception as e:
        print(f"[AUTH] Password hashing error: {e}")
        raise

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password with error handling"""
    try:
        if not plain_password or not hashed_password:
            return False
        return pwd_context.verify(plain_password, hashed_password)
    except Exception as e:
        print(f"[AUTH] Password verification error: {e}")
        return False

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT token with validation"""
    try:
        if not SECRET_KEY or SECRET_KEY == "your-secret-key-change-in-production":
            print("[AUTH] WARNING: Using default JWT secret key")
        
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire, "iat": datetime.utcnow()})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    except Exception as e:
        print(f"[AUTH] JWT creation error: {e}")
        raise

def decode_access_token(token: str) -> dict:
    """Decode JWT token with detailed error handling"""
    try:
        if not token:
            raise HTTPException(status_code=401, detail="Token is required")
        
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Validate required claims
        if "sub" not in payload:
            raise HTTPException(status_code=401, detail="Invalid token format")
        
        return payload
    except jwt.ExpiredSignatureError:
        print("[AUTH] Token expired")
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError as e:
        print(f"[AUTH] Invalid token: {e}")
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception as e:
        print(f"[AUTH] Token decode error: {e}")
        raise HTTPException(status_code=401, detail="Token validation failed")

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    """Get current authenticated user with robust error handling"""
    try:
        print(f"[AUTH] Validating user token")
        
        if not credentials or not credentials.credentials:
            raise HTTPException(status_code=401, detail="Authorization token required")
        
        payload = decode_access_token(credentials.credentials)
        user_id = payload.get("sub")
        
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token: missing user ID")
        
        try:
            user = await User.get(user_id)
            if user is None:
                print(f"[AUTH] User not found for ID: {user_id}")
                raise HTTPException(status_code=401, detail="User not found")
            
            print(f"[AUTH] User authenticated: {user.email}")
            return user
        except Exception as e:
            print(f"[AUTH] Database error during user lookup: {e}")
            raise HTTPException(status_code=500, detail="Authentication service error")
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"[AUTH] Unexpected authentication error: {e}")
        raise HTTPException(status_code=401, detail="Authentication failed")

# Optional: get user or None (for endpoints that work with/without auth)
async def get_current_user_optional(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Optional[User]:
    """Get current user if authenticated, otherwise None"""
    if not credentials:
        return None
    
    try:
        return await get_current_user(credentials)
    except HTTPException:
        return None

# Alternative optional auth that doesn't require Bearer header
security_optional = HTTPBearer(auto_error=False)

async def get_current_user_optional_no_error(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_optional)) -> Optional[User]:
    """Get current user if authenticated, otherwise None - doesn't error on missing auth header"""
    # Import Request here to avoid circular imports
    from fastapi import Request
    
    if not credentials:
        return None
    
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = payload.get("sub")
        if user_id is None:
            return None
        
        user = await User.get(user_id)
        return user
    except Exception as e:
        print(f"[AUTH] Optional auth failed: {e}")
        return None

async def get_current_user_safe_for_options(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_optional)
) -> Optional[User]:
    """OPTIONS-safe authentication dependency that skips auth for OPTIONS requests"""
    # Skip authentication for OPTIONS requests (CORS preflight)
    if request.method == "OPTIONS":
        return None
    
    return await get_current_user_optional_no_error(credentials)

def create_options_safe_dependency():
    """Create a dependency that handles OPTIONS requests safely"""
    async def dependency(
        request: Request,
        credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_optional)
    ) -> Optional[User]:
        # Skip authentication for OPTIONS requests (CORS preflight)
        if request.method == "OPTIONS":
            return None
        
        if not credentials:
            return None
        
        try:
            payload = decode_access_token(credentials.credentials)
            user_id = payload.get("sub")
            if user_id is None:
                return None
            
            user = await User.get(user_id)
            return user
        except Exception as e:
            print(f"[AUTH] Optional auth failed: {e}")
            return None
    
    return dependency

# Create the dependency instance
get_user_options_safe = create_options_safe_dependency()