from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import UserInput, AnalysisResult
from calculator import calculate_emissions
from recommendations import generate_recommendations
from ai_engine import generate_ai_insight
from weather_service import get_weather
from pdf_processor import extract_bill_data
import uvicorn
import os
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

app = FastAPI(title="Impact Tracker API")

# In-memory state for committed actions
committed_actions = []

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Impact Tracker Backend Running"}

@app.post("/calculate", response_model=AnalysisResult)
async def calculate_impact(data: UserInput):
    # 0. Context
    weather = get_weather(data.city)
    
    # 1. Calculate Emissions
    calc_result = calculate_emissions(data)
    
    # 2. Generate Recommendations
    recs = generate_recommendations(data, calc_result)
    
    # 3. AI Insight
    # Prepare result dict for AI
    result_summary = {
        "total_emissions_kg": calc_result["total"],
        "top_contributor": calc_result["top_contributor"]
    }
    insight = generate_ai_insight(data, result_summary, weather)
    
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
async def commit_action(payload: ActionCommit):
    """Track committed actions"""
    global committed_actions
    
    # Check if already committed
    if not any(a.get("action_id") == payload.action_id for a in committed_actions):
        committed_actions.append({
            "action_id": payload.action_id,
            "title": payload.action_title,
            "monthly_saving": payload.monthly_saving
        })
        print(f"[ACTION] Committed: {payload.action_title} (Saving: ₹{payload.monthly_saving}/month)")
    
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
async def get_progress():
    """Get current action progress"""
    total_monthly_saving = sum(a["monthly_saving"] for a in committed_actions)
    actions_count = len(committed_actions)
    
    # Estimate CO2 savings: ~0.06 kg CO2 per rupee saved in electricity
    # Other actions have varying conversion rates
    estimated_co2_reduction = total_monthly_saving * 0.06
    
    return {
        "committed_actions": committed_actions,
        "actions_count": actions_count,
        "total_monthly_saving": total_monthly_saving,
        "estimated_co2_reduction": estimated_co2_reduction
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=False)
