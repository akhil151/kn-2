from models import UserInput, EmissionBreakdown

# Factors
GRID_EMISSION_FACTOR = 0.82  # kg CO2 per kWh (India approx)
AC_POWER_KW = 1.5           # Average 1.5 ton AC

# New transport factors (per km)
TRANSPORT_FACTORS_PER_KM = {
    "Car": 0.12,    # kg CO2 per km  
    "Bike": 0.0,    # kg CO2 per km (zero emission)
    "Public": 0.04  # kg CO2 per km (shared transport)
}

# Waste impact multipliers
WASTE_MULTIPLIERS = {
    "Mixed": 1.10,      # +10% overall emissions
    "Segregated": 1.0,  # no change
    "Compost": 0.95     # -5% overall emissions
}

# Solar reduction factor
SOLAR_REDUCTION_FACTOR = 0.70  # 30% reduction in electricity emissions

def calculate_emissions(input_data: UserInput) -> dict:
    # 1. Electricity (with solar reduction)
    total_elec_kwh = input_data.electricity_kwh
    
    # Estimate AC portion
    estimated_ac_kwh = input_data.ac_hours * AC_POWER_KW * 30
    
    # Cap AC kwh at total kwh
    if estimated_ac_kwh > total_elec_kwh:
        estimated_ac_kwh = total_elec_kwh * 0.9 # Cap at 90%
        
    other_elec_kwh = total_elec_kwh - estimated_ac_kwh
    
    # Calculate base electricity emissions
    elec_emissions = other_elec_kwh * GRID_EMISSION_FACTOR
    ac_emissions = estimated_ac_kwh * GRID_EMISSION_FACTOR
    
    # Apply solar reduction if available
    if input_data.uses_solar:
        elec_emissions *= SOLAR_REDUCTION_FACTOR
        ac_emissions *= SOLAR_REDUCTION_FACTOR
    
    # 2. Transport (Monthly) - based on weekly distance
    weekly_distance = getattr(input_data, 'weekly_distance_km', 100.0)
    transport_factor = TRANSPORT_FACTORS_PER_KM.get(input_data.transport_mode, 0.12)
    transport_emissions = weekly_distance * transport_factor * 4  # 4 weeks per month
    
    # 3. Calculate total before waste modifier
    subtotal = elec_emissions + ac_emissions + transport_emissions
    
    # 4. Apply waste type modifier
    waste_multiplier = WASTE_MULTIPLIERS.get(input_data.waste_type, 1.0)
    
    # Apply waste impact to total
    final_elec = elec_emissions * waste_multiplier
    final_ac = ac_emissions * waste_multiplier
    final_transport = transport_emissions * waste_multiplier
    
    total = final_elec + final_ac + final_transport
    
    breakdown = EmissionBreakdown(
        electricity=round(final_elec, 1),
        transport=round(final_transport, 1),
        waste=round(0, 1),  # Waste is modifier, not direct emission
        ac_impact=round(final_ac, 1)
    )
    
    # Determine Top Contributor
    components = {
        "Electricity": final_elec,
        "AC Impact": final_ac,
        "Transport": final_transport
    }
    top_contributor = max(components, key=components.get)
    
    return {
        "total": round(total, 1),
        "breakdown": breakdown,
        "top_contributor": top_contributor
    }
