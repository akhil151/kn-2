import sys
from models import UserInput

# AI DISABLED FOR HACKATHON STABILITY
# Future enhancement: Integrate Gemini AI for personalized insights

def generate_ai_insight(data: UserInput, result: dict, weather: dict) -> str:
    """
    Rule-based insight generation based on emissions breakdown.
    No external AI dependencies for demo stability.
    """
    print(f"[INSIGHT] Generating rule-based insight for {data.city}", file=sys.stderr)
    
    total_emissions = result.get('total_emissions_kg', 0)
    top_contributor = result.get('top_contributor', 'Electricity')
    
    # Rule-based insights based on top contributor
    insights = {
        "Electricity (Other)": "Your non-AC electricity consumption is the biggest contributor. Consider switching to LED bulbs and energy-efficient appliances to reduce your footprint.",
        "AC Usage": "Air conditioning is your largest impact area. Setting your AC to 24°C instead of 18°C can save 6% energy per degree and significantly reduce emissions.",
        "Transport": "Your daily commute generates the most emissions. Consider carpooling 2-3 days per week or switching to public transport to cut your carbon footprint by 40%.",
        "Waste": "Improper waste disposal contributes to methane emissions. Start segregating wet and dry waste to prevent greenhouse gas generation in landfills."
    }
    
    base_insight = insights.get(top_contributor, "Focus on reducing your biggest impact area first for maximum effect.")
    
    # Add weather context if available
    if weather and weather.get('temp'):
        temp = weather['temp']
        if temp > 35 and 'AC' in top_contributor:
            base_insight += " With current high temperatures, optimizing AC usage will have immediate impact."
        elif temp < 20:
            base_insight += " Cooler weather means less AC need - a perfect time to build energy-saving habits."
    
    # Add urgency based on total emissions
    if total_emissions > 500:
        base_insight += " Your footprint is significantly above average - immediate action is crucial."
    elif total_emissions > 300:
        base_insight += " You're on the higher end - small changes can make a big difference."
    else:
        base_insight += " You're doing well - keep optimizing to reach net zero."
    
    print(f"[INSIGHT] Generated: {base_insight[:50]}...", file=sys.stderr)
    return base_insight

