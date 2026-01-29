from models import UserInput, Recommendation

def generate_recommendations(data: UserInput, emissions: dict) -> list[Recommendation]:
    recs = []
    
    # 1. Electricity / Solar
    if data.electricity_cost > 2000 and not data.uses_solar:
        recs.append(Recommendation(
            id="solar",
            title="Install Rooftop Solar",
            description=f"Your bill of ₹{data.electricity_cost} is high enough to recover solar investment in ~4 years.",
            impact="High",
            cost_saving=data.electricity_cost * 0.8, # Est 80% saving
            effort="Hard"
        ))
    elif data.uses_solar and data.electricity_cost > 1500:
        recs.append(Recommendation(
            id="solar_expand",
            title="Expand Solar Capacity",
            description="Your current solar setup could be expanded to cover more of your usage.",
            impact="Medium",
            cost_saving=data.electricity_cost * 0.3,
            effort="Hard"
        ))
    
    # 2. AC Optimization
    if data.ac_hours > 4:
        savings = (data.ac_hours - 4) * 1.5 * 30 * 8 # Saving if reduced to 4 hrs
        recs.append(Recommendation(
            id="ac_opt",
            title="Optimize AC Usage",
            description="Running AC at 24°C instead of 18°C saves 6% electricity per degree.",
            impact="Medium",
            cost_saving=savings,
            effort="Easy"
        ))

    # 3. Transport - Enhanced with distance consideration
    weekly_distance = getattr(data, 'weekly_distance_km', 100.0)
    
    if data.transport_mode == "Car" and weekly_distance > 50:
        fuel_savings = weekly_distance * 4 * 6  # ₹6 per km approximate fuel cost
        recs.append(Recommendation(
            id="carpool",
            title="Reduce Car Travel",
            description=f"With {weekly_distance}km/week by car, carpooling or public transport 2 days saves 40% emissions.",
            impact="High",
            cost_saving=fuel_savings * 0.4, # 40% saving
            effort="Medium"
        ))
    elif data.transport_mode == "Car" and weekly_distance <= 50:
        recs.append(Recommendation(
            id="bike_short",
            title="Switch to Bike for Short Trips",
            description="For short distances, cycling reduces emissions to zero and saves fuel.",
            impact="Medium",
            cost_saving=weekly_distance * 4 * 6 * 0.5,
            effort="Easy"
        ))
    elif data.transport_mode == "Public" and weekly_distance > 100:
        recs.append(Recommendation(
            id="transport_opt",
            title="Optimize Public Transport Routes",
            description="Combine trips and use express routes to reduce overall travel time and emissions.",
            impact="Low",
            cost_saving=200.0,
            effort="Easy"
        ))
        
    # 4. Waste Management - Dynamic based on type
    if data.waste_type == "Mixed":
         recs.append(Recommendation(
            id="segregate",
            title="Start Segregating Waste",
            description="Segregating wet and dry waste prevents methane generation and reduces your total footprint by 10%.",
            impact="Medium",
            cost_saving=0.0,
            effort="Easy"
        ))
    elif data.waste_type == "Segregated":
        recs.append(Recommendation(
            id="compost",
            title="Start Home Composting",
            description="Composting organic waste can reduce your overall footprint by 15% and provide natural fertilizer.",
            impact="Medium",
            cost_saving=500.0,  # Fertilizer savings
            effort="Medium"
        ))

    # 5. Energy Efficiency (if high electricity but no solar)
    if data.electricity_kwh > 300 and not data.uses_solar:
        recs.append(Recommendation(
            id="led_upgrade",
            title="Upgrade to LED Lighting",
            description="LED bulbs use 75% less energy and last 25x longer than incandescent bulbs.",
            impact="Medium",
            cost_saving=data.electricity_cost * 0.15,
            effort="Easy"
        ))

    # Ranking Logic: High Impact First, then High Savings
    def rank_score(rec):
        score = 0
        if rec.impact == "High": score += 100
        elif rec.impact == "Medium": score += 50
        
        score += rec.cost_saving / 100 # Add points for every 100rs saved
        
        if rec.effort == "Easy": score += 20
        elif rec.effort == "Medium": score += 10
        elif rec.effort == "Hard": score -= 10
        
        return score

    recs.sort(key=rank_score, reverse=True)
    
    # DEBUG: Verify data-driven logic
    top_contributor = emissions.get("top_contributor", "Unknown")
    top_action = recs[0].id if recs else "None"
    print(f"[RECOMMENDATIONS] Top Contributor: {top_contributor} | Top Action: {top_action}")
    print(f"[RECOMMENDATIONS] Total Actions Generated: {len(recs)}")
    for i, rec in enumerate(recs, 1):
        print(f"  {i}. {rec.id}: score={rank_score(rec):.0f}, cost_saving=₹{rec.cost_saving:.0f}, impact={rec.impact}")
    
    return recs
