from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from models import UserInput, AnalysisResult
from calculator import calculate_emissions
from recommendations import generate_recommendations
from ai_engine import generate_ai_insight
from weather_service import get_weather
from pdf_processor import extract_bill_data
from database import connect_to_mongo, close_mongo_connection, database
from auth import get_current_user, get_current_user_optional_no_error, get_user_options_safe, hash_password, verify_password, create_access_token
from db_models import User, ImpactRecord, CommittedAction, UserCreate, UserLogin, TokenResponse, UserResponse
import uvicorn
import os
from dotenv import load_dotenv
from pydantic import BaseModel, EmailStr
from datetime import timedelta

load_dotenv()

app = FastAPI(title="Impact Tracker API")

# CRITICAL: CORS MIDDLEWARE MUST BE FIRST
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174", 
        "http://localhost:5175"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database events
@app.on_event("startup")
async def startup_db_client():
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_mongo_connection()

# In-memory state for committed actions (will be migrated to DB per user)
committed_actions = []

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Impact Tracker Backend Running"}

@app.get("/health")
async def health_check():
    """Health check endpoint for testing"""
    return {"status": "ok", "message": "Backend is healthy"}

# ========================================
# AUTHENTICATION ENDPOINTS
# ========================================

@app.get("/auth/ping")
async def auth_ping():
    """Test endpoint to verify auth routing"""
    return {"status": "ok", "message": "Auth router is working"}

@app.post("/auth/signup", response_model=TokenResponse)
async def signup(user_data: UserCreate):
    """User registration with organization support"""
    try:
        print(f"[AUTH] Signup attempt for email: {user_data.email}")
        
        # Validate database connection
        if not database.client:
            print("[AUTH] Database not connected")
            raise HTTPException(status_code=503, detail="Database service unavailable")
        
        # Check if user already exists
        existing_user = await User.find_one(User.email == user_data.email)
        if existing_user:
            print(f"[AUTH] Email already exists: {user_data.email}")
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Validate organization fields
        if user_data.user_type == "organization":
            if not user_data.organization_name:
                raise HTTPException(status_code=400, detail="Organization name required")
            if not user_data.member_count or user_data.member_count < 1:
                raise HTTPException(status_code=400, detail="Valid member count required")
        
        # Hash password with error handling
        try:
            password_hash = hash_password(user_data.password)
        except Exception as e:
            print(f"[AUTH] Password hashing failed: {e}")
            raise HTTPException(status_code=500, detail="Failed to process password")
        
        # Create user
        user = User(
            email=user_data.email,
            password_hash=password_hash,
            user_type=user_data.user_type,
            organization_name=user_data.organization_name,
            member_count=user_data.member_count
        )
        
        # Insert user with error handling
        try:
            await user.insert()
            print(f"[AUTH] User created successfully: {user.email}")
        except Exception as e:
            print(f"[AUTH] Database insert failed: {e}")
            raise HTTPException(status_code=500, detail="Failed to create user account")
        
        # Generate token with error handling
        try:
            access_token = create_access_token(data={"sub": str(user.id)})
        except Exception as e:
            print(f"[AUTH] Token generation failed: {e}")
            raise HTTPException(status_code=500, detail="Failed to generate authentication token")
        
        response_data = {
            "access_token": access_token,
            "user": {
                "id": str(user.id),
                "email": user.email,
                "user_type": user.user_type,
                "organization_name": user.organization_name,
                "member_count": user.member_count
            }
        }
        
        print(f"[AUTH] Signup successful for: {user.email}")
        return response_data
        
    except HTTPException:
        # Re-raise HTTP exceptions (they're handled properly by FastAPI)
        raise
    except Exception as e:
        # Catch any unexpected errors
        import traceback
        print(f"[AUTH] Unexpected error in signup: {e}")
        print(f"[AUTH] Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail="Internal server error during signup")

@app.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    """User login"""
    try:
        print(f"[AUTH] Login attempt for email: {credentials.email}")
        
        # Validate database connection
        if not database.client:
            print("[AUTH] Database not connected")
            raise HTTPException(status_code=503, detail="Database service unavailable")
        
        # Find user
        user = await User.find_one(User.email == credentials.email)
        if not user:
            print(f"[AUTH] User not found: {credentials.email}")
            raise HTTPException(status_code=400, detail="Invalid email or password")
        
        # Verify password
        try:
            if not verify_password(credentials.password, user.password_hash):
                print(f"[AUTH] Invalid password for: {credentials.email}")
                raise HTTPException(status_code=400, detail="Invalid email or password")
        except Exception as e:
            print(f"[AUTH] Password verification failed: {e}")
            raise HTTPException(status_code=500, detail="Authentication service error")
        
        # Generate token
        try:
            access_token = create_access_token(data={"sub": str(user.id)})
        except Exception as e:
            print(f"[AUTH] Token generation failed: {e}")
            raise HTTPException(status_code=500, detail="Failed to generate authentication token")
        
        response_data = {
            "access_token": access_token,
            "user": {
                "id": str(user.id),
                "email": user.email,
                "user_type": user.user_type,
                "organization_name": user.organization_name,
                "member_count": user.member_count
            }
        }
        
        print(f"[AUTH] Login successful for: {user.email}")
        return response_data
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Catch any unexpected errors
        import traceback
        print(f"[AUTH] Unexpected error in login: {e}")
        print(f"[AUTH] Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail="Internal server error during login")

@app.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    try:
        print(f"[AUTH] /me request for user: {current_user.email}")
        return {
            "id": str(current_user.id),
            "email": current_user.email,
            "user_type": current_user.user_type,
            "organization_name": current_user.organization_name,
            "member_count": current_user.member_count
        }
    except Exception as e:
        print(f"[AUTH] Error in /me endpoint: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve user information")

@app.post("/calculate", response_model=AnalysisResult)
async def calculate_impact(
    data: UserInput, 
    current_user: User = Depends(get_user_options_safe)
):
    """Calculate environmental impact with optional authentication"""
    
    # Add user context to data if authenticated
    if current_user:
        data.user_type = current_user.user_type
        data.organization_name = current_user.organization_name
        data.member_count = current_user.member_count
    
    # 0. Context
    weather = get_weather(data.city)
    
    # 1. Calculate Emissions
    calc_result = calculate_emissions(data)
    
    # 2. Generate Recommendations
    recs = generate_recommendations(data, calc_result)
    
    # 3. AI Insight (now with user context)
    result_summary = {
        "total_emissions_kg": calc_result["total"],
        "top_contributor": calc_result["top_contributor"]
    }
    insight = generate_ai_insight(data, result_summary, weather)
    
    # 4. Persist data if user is authenticated
    if current_user:
        try:
            impact_record = ImpactRecord(
                user_id=str(current_user.id),
                electricity_kwh=data.electricity_kwh,
                electricity_cost=data.electricity_cost,
                ac_hours=data.ac_hours,
                transport_mode=data.transport_mode,
                waste_type=data.waste_type,
                city=data.city,
                weekly_distance_km=data.weekly_distance_km,
                uses_solar=data.uses_solar,
                total_emissions_kg=calc_result["total"],
                breakdown=calc_result["breakdown"],
                top_contributor=calc_result["top_contributor"]
            )
            await impact_record.insert()
            print(f"[DB] Saved impact record for user {current_user.email}")
        except Exception as e:
            print(f"[DB] Warning: Failed to save impact record: {e}")
            # Continue without failing - data persistence is optional
    
    return {
        "total_emissions_kg": calc_result["total"],
        "breakdown": calc_result["breakdown"],
        "top_contributor": calc_result["top_contributor"],
        "recommendations": recs,
        "ai_insight": insight,
        "weather_context": weather
    }

@app.post("/upload")
async def upload_bill(file: UploadFile = File(...)):
    """
    Upload electricity bill and extract kWh and cost.
    
    Returns 200 if kWh is found (cost is optional).
    Returns 400 if extraction fails entirely.
    """
    if not file.content_type.startswith("image/") and file.content_type != "application/pdf":
        raise HTTPException(400, "Invalid file type. Upload Image or PDF.")
    
    contents = await file.read()
    
    print(f"[UPLOAD] Received file: {file.filename} Type: {file.content_type} Size: {len(contents)} bytes")
    extracted = extract_bill_data(contents, file.content_type)
    print(f"[UPLOAD] Extraction Result: {extracted}")
    
    # Return 200 if kWh found (cost is optional)
    if extracted and extracted.get("kwh"):
        print(f"[UPLOAD] ✅ Success: kWh={extracted.get('kwh')}, Cost={extracted.get('cost')}")
        return {
            "success": True, 
            "data": extracted,
            "message": "Bill data extracted successfully" if extracted.get("cost") else "Electricity usage found, but cost not detected"
        }
    
    # Return 400 if extraction completely failed
    print(f"[UPLOAD] ❌ Failed: Unable to extract electricity usage")
    raise HTTPException(
        status_code=400, 
        detail="Unable to extract electricity usage from the bill. Please enter your consumption and cost manually."
    )

class ActionCommit(BaseModel):
    action_id: str
    action_title: str
    monthly_saving: float

@app.post("/action/commit")
async def commit_action(
    payload: ActionCommit, 
    current_user: User = Depends(get_user_options_safe)
):
    """Track committed actions with optional authentication"""
    
    if current_user:
        # Authenticated user - persist to database
        try:
            # Check if already committed
            existing = await CommittedAction.find_one(
                CommittedAction.user_id == str(current_user.id),
                CommittedAction.action_id == payload.action_id
            )
            
            if not existing:
                committed_action = CommittedAction(
                    user_id=str(current_user.id),
                    action_id=payload.action_id,
                    action_title=payload.action_title,
                    monthly_saving=payload.monthly_saving
                )
                await committed_action.insert()
                print(f"[ACTION] Committed: {payload.action_title} for user {current_user.email}")
            
            # Get all committed actions for this user
            user_actions = await CommittedAction.find(CommittedAction.user_id == str(current_user.id)).to_list()
            
            committed_actions_list = [
                {
                    "action_id": action.action_id,
                    "title": action.action_title,
                    "monthly_saving": action.monthly_saving
                }
                for action in user_actions
            ]
            
            total_monthly_saving = sum(action.monthly_saving for action in user_actions)
            actions_count = len(user_actions)
            
        except Exception as e:
            print(f"[DB] Warning: Failed to persist action: {e}")
            # Fall back to in-memory for this session
            return await _commit_action_memory(payload)
            
    else:
        # Anonymous user - use in-memory storage
        return await _commit_action_memory(payload)
    
    return {
        "success": True,
        "committed_actions": committed_actions_list,
        "total_monthly_saving": total_monthly_saving,
        "actions_count": actions_count
    }

async def _commit_action_memory(payload: ActionCommit):
    """Fallback to in-memory action tracking"""
    global committed_actions
    
    # Check if already committed
    if not any(a.get("action_id") == payload.action_id for a in committed_actions):
        committed_actions.append({
            "action_id": payload.action_id,
            "title": payload.action_title,
            "monthly_saving": payload.monthly_saving
        })
        print(f"[ACTION] Committed (memory): {payload.action_title} (Saving: ₹{payload.monthly_saving}/month)")
    
    # Calculate progress
    total_monthly_saving = sum(a["monthly_saving"] for a in committed_actions)
    actions_count = len(committed_actions)
    
    return {
        "success": True,
        "committed_actions": committed_actions,
        "total_monthly_saving": total_monthly_saving,
        "actions_count": actions_count
    }

@app.get("/actions/progress")
async def get_progress(
    current_user: User = Depends(get_user_options_safe)
):
    """Get current action progress with optional authentication"""
    
    if current_user:
        # Authenticated user - load from database
        try:
            user_actions = await CommittedAction.find(CommittedAction.user_id == str(current_user.id)).to_list()
            
            committed_actions_list = [
                {
                    "action_id": action.action_id,
                    "title": action.action_title,
                    "monthly_saving": action.monthly_saving
                }
                for action in user_actions
            ]
            
            total_monthly_saving = sum(action.monthly_saving for action in user_actions)
            actions_count = len(user_actions)
            estimated_co2_reduction = total_monthly_saving * 0.06
            
            return {
                "committed_actions": committed_actions_list,
                "actions_count": actions_count,
                "total_monthly_saving": total_monthly_saving,
                "estimated_co2_reduction": estimated_co2_reduction
            }
            
        except Exception as e:
            print(f"[DB] Warning: Failed to load progress: {e}")
            # Fall back to in-memory
            pass
    
    # Anonymous user or database error - use in-memory
    total_monthly_saving = sum(a["monthly_saving"] for a in committed_actions)
    actions_count = len(committed_actions)
    estimated_co2_reduction = total_monthly_saving * 0.06
    
    return {
        "committed_actions": committed_actions,
        "actions_count": actions_count,
        "total_monthly_saving": total_monthly_saving,
        "estimated_co2_reduction": estimated_co2_reduction
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=False)
