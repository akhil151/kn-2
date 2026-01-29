from pydantic import BaseModel, Field
from typing import Literal, Dict, Optional, List

class UserInput(BaseModel):
    electricity_kwh: float = Field(..., description="Monthly electricity consumption in kWh")
    electricity_cost: float = Field(..., description="Monthly electricity bill in INR")
    ac_hours: float = Field(..., description="Daily AC usage in hours")
    transport_mode: Literal["Car", "Bike", "Public"] = Field(..., description="Primary mode of transport")
    waste_type: Literal["Mixed", "Segregated", "Compost"] = Field(..., description="Waste handling method")
    city: str = Field(..., description="City for weather context")
    
    # New fields (optional with defaults)
    weekly_distance_km: Optional[float] = Field(default=100.0, description="Weekly travel distance in km")
    uses_solar: Optional[bool] = Field(default=False, description="Uses solar panels")
    
    # User context (will be added by backend, not sent by frontend)
    user_type: Optional[Literal["individual", "organization"]] = Field(default="individual", description="User type")
    organization_name: Optional[str] = Field(default=None, description="Organization name if applicable")
    member_count: Optional[int] = Field(default=None, description="Number of organization members")

    class Config:
        json_schema_extra = {
            "example": {
                "electricity_kwh": 350.5,
                "electricity_cost": 2500.0,
                "ac_hours": 6.0,
                "transport_mode": "Car",
                "waste_type": "Mixed",
                "city": "Mumbai",
                "weekly_distance_km": 100.0,
                "uses_solar": False
            }
        }

class EmissionBreakdown(BaseModel):
    electricity: float
    transport: float
    waste: float
    ac_impact: float

class Recommendation(BaseModel):
    id: str
    title: str
    description: str
    impact: Literal["High", "Medium", "Low"]
    cost_saving: float
    effort: Literal["Easy", "Medium", "Hard"]

class AnalysisResult(BaseModel):
    total_emissions_kg: float
    breakdown: EmissionBreakdown
    top_contributor: str
    recommendations: List[Recommendation]
    ai_insight: Optional[str] = "Insight loading..."
    weather_context: Optional[dict] = None
