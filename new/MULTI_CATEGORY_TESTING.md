# Multi-Category Impact Tracker - Testing Guide

## Test Scenarios

### Test 1: Electricity-Only (Baseline)
**Input:**
- electricity_kwh: 300
- electricity_cost: 2000
- ac_hours: 4
- transport_mode: "Bike"
- waste_type: "Segregated"
- weekly_distance_km: 50
- uses_solar: false

**Expected:**
- Total emissions: ~246 kg CO₂ (300 * 0.82)
- Top contributor: Electricity
- Recommendations: LED upgrade, possibly AC optimization
- No solar recommendation (cost < ₹2000)

### Test 2: High Transport Impact
**Input:**
- electricity_kwh: 200
- electricity_cost: 1500
- ac_hours: 2
- transport_mode: "Car"
- waste_type: "Mixed"
- weekly_distance_km: 200
- uses_solar: false

**Expected:**
- Transport emissions: 200 * 4 * 0.12 = 96 kg CO₂
- Electricity emissions: 200 * 0.82 * 1.1 = 180.4 kg CO₂ (waste multiplier)
- Top contributor: Transport
- Recommendations: Carpool/reduce car travel (high priority)

### Test 3: Solar User
**Input:**
- electricity_kwh: 400
- electricity_cost: 3000
- ac_hours: 6
- transport_mode: "Public"
- waste_type: "Compost"
- weekly_distance_km: 80
- uses_solar: true

**Expected:**
- Electricity emissions: 400 * 0.82 * 0.7 * 0.95 = 217.3 kg CO₂ (solar + compost reduction)
- Recommendations: Solar expansion (not install), AC optimization
- Dashboard shows "Solar Enabled"

### Test 4: Mixed High Impact
**Input:**
- electricity_kwh: 500
- electricity_cost: 4000
- ac_hours: 8
- transport_mode: "Car"
- waste_type: "Mixed"
- weekly_distance_km: 150
- uses_solar: false

**Expected:**
- High emissions across all categories
- Multiple recommendations visible
- Top contributor likely Electricity
- Waste adds 10% to everything

## Verification Points

### Backend
1. Calculator handles new fields correctly
2. Solar reduction applies only when uses_solar=true
3. Transport uses distance-based calculation
4. Waste acts as multiplier on total

### Frontend
1. New form fields appear in Upload page
2. Dashboard shows enhanced stats
3. Context page explains all categories
4. Action Plan includes new recommendations

### Recommendations
1. Solar install vs expand logic works
2. Transport recommendations vary by distance
3. Waste recommendations progress: Mixed → Segregated → Compost
4. All recommendations have dynamic descriptions

## Manual Testing Steps

1. **Test Basic Flow:**
   - Open app
   - Fill form with Test 1 data
   - Save & check Dashboard
   - View Action Plan
   - Check Context explanations

2. **Test Transport Impact:**
   - Change to Car + 200km/week
   - Verify transport becomes significant
   - Check transport-specific recommendations

3. **Test Solar Impact:**
   - Enable "Uses Solar"
   - Verify electricity emissions reduced
   - Check dashboard shows "Solar Enabled"
   - Verify solar expansion recommendation

4. **Test Waste Impact:**
   - Try Mixed → Segregated → Compost
   - Verify total emissions change
   - Check appropriate recommendations

5. **Test Edge Cases:**
   - Very low electricity (100 kWh)
   - Very high transport (300km/week)
   - All optimizations enabled

## Expected Outputs

### Console Logs (Backend)
```
[RECOMMENDATIONS] Top Contributor: Electricity | Top Action: solar
[RECOMMENDATIONS] Total Actions Generated: 4
  1. solar: score=320, cost_saving=₹3200, impact=High
  2. carpool: score=180, cost_saving=₹3600, impact=High
  3. ac_opt: score=90, cost_saving=₹960, impact=Medium
  4. segregate: score=70, cost_saving=₹0, impact=Medium
```

### UI Behavior
- Dashboard shows 4 main stats + 3 secondary stats
- Context page has 7 data summary fields
- Upload form has 8 input fields
- Action Plan shows 3-5 recommendations (varies by input)

## Success Criteria

✅ Existing electricity functionality unchanged
✅ New categories add to total emissions appropriately  
✅ Solar reduces electricity impact by 30%
✅ Transport varies by mode and distance
✅ Waste acts as overall modifier
✅ Recommendations change based on all factors
✅ Dashboard explains all categories
✅ Context page interprets holistically
✅ No crashes or undefined errors
✅ All form fields work correctly

## Risk Mitigation

- All new fields have sensible defaults
- Backward compatibility with missing fields
- Calculator handles edge cases (zero values)
- UI gracefully handles missing data
- Error boundaries prevent crashes

## Performance Check

- Calculation time should remain <100ms
- No memory leaks from new state
- Dashboard renders smoothly
- Form interactions responsive

This multi-category system maintains simplicity while providing comprehensive sustainability tracking across electricity, transport, waste, and renewables.