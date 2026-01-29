import sys
import os
from models import UserInput
from dotenv import load_dotenv

load_dotenv()

# Import Gemini AI
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
    
    # Configure Gemini
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
    else:
        GEMINI_AVAILABLE = False
        print("[AI] Warning: GEMINI_API_KEY not found in environment", file=sys.stderr)
except ImportError:
    GEMINI_AVAILABLE = False
    print("[AI] Warning: google-genai not installed", file=sys.stderr)

def generate_ai_insight(data: UserInput, result: dict, weather: dict) -> str:
    """
    Generate AI-powered insights using Gemini API with fallback to rule-based logic.
    """
    if GEMINI_AVAILABLE and api_key:
        try:
            return _generate_gemini_insight(data, result, weather)
        except Exception as e:
            print(f"[AI] Gemini failed: {e}. Using fallback.", file=sys.stderr)
            return _generate_fallback_insight(data, result, weather)
    else:
        print(f"[AI] Using fallback (Gemini not available)", file=sys.stderr)
        return _generate_fallback_insight(data, result, weather)

def _generate_gemini_insight(data: UserInput, result: dict, weather: dict) -> str:
    """Generate insight using Gemini AI"""
    
    total_emissions = result.get('total_emissions_kg', 0)
    top_contributor = result.get('top_contributor', 'Electricity')
    user_type = getattr(data, 'user_type', 'individual')
    member_count = getattr(data, 'member_count', 1)
    
    # Create context-aware prompt
    prompt = f"""
    You are an environmental sustainability expert analyzing emission data for a {user_type}.
    
    Context:
    - User Type: {user_type}
    - Total Emissions: {total_emissions:.1f} kg CO2/month
    - Top Contributor: {top_contributor}
    - City: {data.city}
    - Transport: {data.transport_mode}
    - Waste: {data.waste_type}
    - Solar Usage: {data.uses_solar}
    """
    
    if user_type == "organization":
        prompt += f"- Organization: {getattr(data, 'organization_name', 'Unknown')} ({member_count} members)\n"
        prompt += f"- Per-member emissions: {total_emissions/member_count:.1f} kg CO2/month\n"
    
    if weather and weather.get('temp'):
        prompt += f"- Current Temperature: {weather['temp']}°C\n"
    
    prompt += f"""
    
    Requirements:
    1. Provide a 2-3 sentence explanation focusing on the top contributor ({top_contributor})
    2. Explain WHY this is the main impact area
    3. Give specific, actionable context for this user type
    4. Consider the local weather if relevant
    5. Be encouraging but honest about the impact level
    6. Do NOT provide numeric calculations or savings estimates
    
    Write in a helpful, expert tone. Keep it concise and actionable.
    """
    
    response = model.generate_content(prompt)
    insight = response.text.strip()
    
    print(f"[AI] Gemini generated: {insight[:50]}...", file=sys.stderr)
    return insight

def _generate_fallback_insight(data: UserInput, result: dict, weather: dict) -> str:
    """
    Rule-based insight generation (fallback when AI is unavailable).
    """
    print(f"[INSIGHT] Generating rule-based insight for {data.city}", file=sys.stderr)
    
    total_emissions = result.get('total_emissions_kg', 0)
    top_contributor = result.get('top_contributor', 'Electricity')
    user_type = getattr(data, 'user_type', 'individual')
    member_count = getattr(data, 'member_count', 1)
    
    # Base insights by top contributor
    insights = {
        "Electricity (Other)": "Your non-AC electricity consumption is the biggest contributor. Consider switching to LED bulbs and energy-efficient appliances to reduce your footprint.",
        "AC Usage": "Air conditioning is your largest impact area. Setting your AC to 24°C instead of 18°C can save 6% energy per degree and significantly reduce emissions.",
        "Transport": "Your daily commute generates the most emissions. Consider carpooling 2-3 days per week or switching to public transport to cut your carbon footprint by 40%.",
        "Waste": "Improper waste disposal contributes to methane emissions. Start segregating wet and dry waste to prevent greenhouse gas generation in landfills."
    }
    
    base_insight = insights.get(top_contributor, "Focus on reducing your biggest impact area first for maximum effect.")
    
    # Organization-specific context
    if user_type == "organization" and member_count > 1:
        per_member = total_emissions / member_count
        base_insight += f" With {member_count} team members, your per-person footprint of {per_member:.1f} kg CO2/month shows room for organization-wide improvements."
    
    # Add weather context if available
    if weather and weather.get('temp'):
        temp = weather['temp']
        if temp > 35 and 'AC' in top_contributor:
            base_insight += " With current high temperatures, optimizing AC usage will have immediate impact."
        elif temp < 20:
            base_insight += " Cooler weather means less AC need - a perfect time to build energy-saving habits."
    
    # Add urgency based on total emissions
    if user_type == "organization":
        # For organizations, use per-member comparison
        per_member = total_emissions / member_count if member_count > 0 else total_emissions
        if per_member > 400:
            base_insight += " Each team member's impact is above average - coordinated action can create significant change."
        else:
            base_insight += " Your team is doing well per-person - optimize further to lead by example."
    else:
        # For individuals
        if total_emissions > 500:
            base_insight += " Your footprint is significantly above average - immediate action is crucial."
        elif total_emissions > 300:
            base_insight += " You're on the higher end - small changes can make a big difference."
        else:
            base_insight += " You're doing well - keep optimizing to reach net zero."
    
    print(f"[INSIGHT] Generated: {base_insight[:50]}...", file=sys.stderr)
    return base_insight

