"""
Database Models using Beanie ODM
"""
from beanie import Document, Indexed
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Literal
from datetime import datetime

class User(Document):
    """Individual or Organization User"""
    email: Indexed(EmailStr, unique=True)
    password_hash: str
    user_type: Literal["individual", "organization"]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Organization-specific fields (only if user_type == "organization")
    organization_name: Optional[str] = None
    member_count: Optional[int] = None

    class Settings:
        name = "users"

class ImpactRecord(Document):
    """Stores user impact calculations and results"""
    user_id: str  # String ID reference to User
    
    # Input data
    electricity_kwh: float
    electricity_cost: float
    ac_hours: float
    transport_mode: Literal["Car", "Bike", "Public"]
    waste_type: Literal["Mixed", "Segregated", "Compost"]
    city: str
    weekly_distance_km: Optional[float] = 100.0
    uses_solar: Optional[bool] = False
    
    # Calculated results
    total_emissions_kg: float
    breakdown: dict  # {"electricity": x, "transport": y, "waste": z, "ac_impact": w}
    top_contributor: str
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "impact_records"

class CommittedAction(Document):
    """Tracks user committed actions"""
    user_id: str  # String ID reference to User
    action_id: str
    action_title: str
    monthly_saving: float
    committed_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "committed_actions"

# Pydantic models for requests/responses
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    user_type: Literal["individual", "organization"]
    organization_name: Optional[str] = None
    member_count: Optional[int] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    user_type: str
    organization_name: Optional[str] = None
    member_count: Optional[int] = None

class TokenResponse(BaseModel):
    access_token: str
    user: UserResponse