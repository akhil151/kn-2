import React from 'react';
import { useApp } from '../context/AppContext';
import { CloudSun, Thermometer, Droplets, AlertCircle, Zap, TrendingUp, Info, Brain, Building2, User } from 'lucide-react';
import clsx from 'clsx';

const Context = () => {
    const { results, userData, user, isAuthenticated } = useApp();
    const weather = results?.weather_context;
    const breakdown = results?.breakdown;
    const aiInsight = results?.ai_insight;

    if (!results) return <div className="p-10 text-center text-slate-500">Loading context...</div>;

    // Determine usage intensity for dynamic messaging
    const kwh = userData.electricity_kwh;
    const cost = userData.electricity_cost;
    const isHighUsage = kwh > 350;
    const isLowUsage = kwh < 150;
    const topContributor = results.top_contributor;

    // Helper: Generate dynamic intensity message
    const getUsageIntensity = () => {
        if (isHighUsage) return { level: 'High', color: 'rose', icon: '⚠️' };
        if (isLowUsage) return { level: 'Low', color: 'emerald', icon: '✓' };
        return { level: 'Moderate', color: 'amber', icon: '→' };
    };

    const intensity = getUsageIntensity();

    // Helper: Interpret top contributor
    const getContributorContext = () => {
        const contexts = {
            'Electricity': userData.uses_solar ? 
                'Despite having solar panels, electricity remains your primary emissions source. Consider expanding capacity or optimizing usage.' :
                'Your electricity consumption is the primary driver of your carbon footprint. Solar installation could significantly reduce this impact.',
            'AC Impact': 'Air conditioning is your biggest emissions source. This is typical in hot climates and can account for 40-60% of electricity usage.',
            'Transport': `Your ${userData.transport_mode.toLowerCase()} commute (${userData.weekly_distance_km || 100}km/week) is your main environmental impact. This represents significant reduction opportunity.`,
            'Waste': `Your ${userData.waste_type.toLowerCase()} waste management approach affects your overall footprint through methane emissions and recycling efficiency.`,
            'Unknown': 'Your footprint comes from a mix of activities.'
        };
        return contexts[topContributor] || contexts['Unknown'];
    };

    return (
        <div className="space-y-6">
            <header>
                <h2 className="text-2xl font-bold text-slate-800">Context & Interpretation</h2>
                <p className="text-slate-500">Understand your data and what it means for your footprint.</p>
            </header>

            {/* ========== SECTION: USER TYPE INDICATOR (if authenticated) ========== */}
            {isAuthenticated && (
                <div className="bg-gradient-to-r from-green-50 to-blue-50 p-4 rounded-xl border border-green-200">
                    <div className="flex items-center space-x-3">
                        {user?.user_type === 'organization' ? (
                            <Building2 size={20} className="text-green-600" />
                        ) : (
                            <User size={20} className="text-green-600" />
                        )}
                        <div>
                            <h3 className="font-semibold text-green-900">
                                {user?.user_type === 'organization' ? 'Organization Account' : 'Individual Account'}
                            </h3>
                            <p className="text-sm text-green-700">
                                {user?.user_type === 'organization' 
                                    ? `Analysis for ${user?.organization_name || 'your organization'} (${user?.member_count || 1} members) - results show aggregated impact`
                                    : 'Personal sustainability tracking - results show your individual impact'
                                }
                            </p>
                        </div>
                    </div>
                </div>
            )}

            {/* ========== SECTION: AI INSIGHTS (PROMINENT) ========== */}
            {aiInsight && (
                <div className="bg-gradient-to-r from-purple-50 to-indigo-50 p-6 rounded-xl border-2 border-purple-200 shadow-sm">
                    <h3 className="font-semibold text-purple-900 flex items-center text-lg mb-4">
                        <Brain size={18} className="mr-2 text-purple-600" />
                        AI-Generated Insights
                        <span className="ml-2 text-xs bg-purple-100 text-purple-700 px-2 py-1 rounded-full font-normal">
                            Powered by Gemini
                        </span>
                    </h3>
                    
                    <div className="bg-white p-4 rounded-lg border border-purple-200">
                        <p className="text-gray-800 leading-relaxed">
                            {aiInsight}
                        </p>
                    </div>

                    <div className="mt-3 text-xs text-purple-600 bg-purple-50 p-2 rounded border">
                        <strong>Note:</strong> This analysis is generated by AI based on your usage patterns, location, and user type. 
                        It provides contextual insights to complement the deterministic calculations below.
                    </div>
                </div>
            )}

            {/* ========== SECTION 1: DATA SUMMARY ========== */}
            <div className="bg-white p-6 rounded-xl border border-slate-200 space-y-4">
                <h3 className="font-semibold text-slate-900 flex items-center text-lg">
                    <Zap size={18} className="mr-2 text-blue-600" />
                    Data Summary
                </h3>
                
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div>
                        <p className="text-xs text-slate-500 uppercase font-semibold">Electricity Usage</p>
                        <p className="text-xl font-bold text-slate-900">{kwh.toFixed(1)} kWh</p>
                        <p className="text-xs text-slate-400">monthly consumption</p>
                    </div>
                    <div>
                        <p className="text-xs text-slate-500 uppercase font-semibold">Bill Amount</p>
                        <p className="text-xl font-bold text-slate-900">₹{cost.toFixed(0)}</p>
                        <p className="text-xs text-slate-400">monthly cost</p>
                    </div>
                    <div>
                        <p className="text-xs text-slate-500 uppercase font-semibold">Transport</p>
                        <p className="text-xl font-bold text-slate-900">{userData.transport_mode}</p>
                        <p className="text-xs text-slate-400">{userData.weekly_distance_km || 100}km/week</p>
                    </div>
                    <div>
                        <p className="text-xs text-slate-500 uppercase font-semibold">Solar Status</p>
                        <p className="text-xl font-bold text-slate-900">{userData.uses_solar ? 'Active' : 'None'}</p>
                        <p className="text-xs text-slate-400">{userData.uses_solar ? '30% reduction' : 'potential savings'}</p>
                    </div>
                </div>

                <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mt-4">
                    <div>
                        <p className="text-xs text-slate-500 uppercase font-semibold">AC Usage</p>
                        <p className="text-xl font-bold text-slate-900">{userData.ac_hours.toFixed(1)} hrs</p>
                        <p className="text-xs text-slate-400">per day</p>
                    </div>
                    <div>
                        <p className="text-xs text-slate-500 uppercase font-semibold">Waste Type</p>
                        <p className="text-xl font-bold text-slate-900">{userData.waste_type}</p>
                        <p className="text-xs text-slate-400">
                            {userData.waste_type === 'Mixed' ? '+10% impact' : 
                             userData.waste_type === 'Compost' ? '-5% impact' : 'neutral impact'}
                        </p>
                    </div>
                    <div>
                        <p className="text-xs text-slate-500 uppercase font-semibold">Location</p>
                        <p className="text-xl font-bold text-slate-900">{userData.city}</p>
                        <p className="text-xs text-slate-400">for weather context</p>
                    </div>
                </div>

                <div className={clsx(
                    "mt-4 p-3 rounded-lg border-2",
                    intensity.color === 'rose' ? 'bg-rose-50 border-rose-200' :
                    intensity.color === 'emerald' ? 'bg-emerald-50 border-emerald-200' :
                    'bg-amber-50 border-amber-200'
                )}>
                    <p className={clsx(
                        "text-sm font-medium",
                        intensity.color === 'rose' ? 'text-rose-700' :
                        intensity.color === 'emerald' ? 'text-emerald-700' :
                        'text-amber-700'
                    )}>
                        {intensity.icon} Your electricity usage is <strong>{intensity.level}</strong>
                        {isHighUsage && '. Optimization actions will have significant impact.'}
                        {isLowUsage && '. Your consumption is already efficient. Focus on other areas.'}
                        {!isHighUsage && !isLowUsage && '. Room for moderate improvements.'}
                    </p>
                </div>
            </div>

            {/* ========== SECTION 2: ENVIRONMENTAL CONTEXT ========== */}
            <div className="bg-white p-6 rounded-xl border border-slate-200 space-y-4">
                <h3 className="font-semibold text-slate-900 flex items-center text-lg">
                    <CloudSun size={18} className="mr-2 text-blue-600" />
                    Environmental Context
                </h3>

                {/* Top Contributor Explanation */}
                <div className="bg-blue-50 p-4 rounded-lg border-l-4 border-blue-600">
                    <p className="text-sm text-blue-900">
                        <strong>Primary Impact:</strong> {getContributorContext()}
                    </p>
                </div>

                {/* Weather Data */}
                {weather ? (
                    <>
                        <div className="bg-gradient-to-br from-blue-400 to-blue-600 rounded-xl p-6 text-white shadow-md">
                            <div className="flex items-center justify-between">
                                <div>
                                    <h4 className="text-3xl font-bold">{weather.temp}°C</h4>
                                    <p className="text-blue-100 capitalize">{weather.description}</p>
                                </div>
                                <CloudSun size={56} className="text-yellow-300 opacity-80" />
                            </div>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <div className="bg-white p-4 rounded-lg border border-slate-200">
                                <h4 className="font-semibold text-slate-900 mb-2 flex items-center text-sm">
                                    <Thermometer size={16} className="mr-2 text-rose-500" />
                                    Cooling Demand Impact
                                </h4>
                                <p className="text-sm text-slate-600 leading-relaxed">
                                    {weather.temp > 28
                                        ? `At ${weather.temp}°C, your AC is likely running most of the day. This directly drives your electricity consumption. Even a 2°C increase in thermostat setting can save 10-15% on cooling costs.`
                                        : `At ${weather.temp}°C, cooling demand is moderate. Natural ventilation and fans may be sufficient during cooler hours.`}
                                </p>
                            </div>

                            <div className="bg-white p-4 rounded-lg border border-slate-200">
                                <h4 className="font-semibold text-slate-900 mb-2 flex items-center text-sm">
                                    <Droplets size={16} className="mr-2 text-blue-500" />
                                    Humidity Effect
                                </h4>
                                <p className="text-sm text-slate-600 leading-relaxed">
                                    At {weather.humidity}% humidity, the air feels heavier and AC must work harder to dehumidify. High humidity reduces AC efficiency by 5-10%. {weather.humidity > 70 ? 'Dehumidification is a significant energy cost right now.' : 'Humidity is manageable.'}
                                </p>
                            </div>
                        </div>
                    </>
                ) : (
                    <div className="bg-yellow-50 p-4 rounded-lg border border-yellow-200 flex items-start space-x-3">
                        <AlertCircle className="text-yellow-600 flex-shrink-0 mt-0.5" size={18} />
                        <div>
                            <h4 className="font-semibold text-yellow-900 text-sm">Weather Data Unavailable</h4>
                            <p className="text-yellow-800 text-xs mt-1">
                                We couldn't fetch weather data for "{userData.city}". This may affect cooling context, but your electricity data is still analyzed.
                            </p>
                        </div>
                    </div>
                )}

                {/* Generic electricity explanation */}
                <div className="bg-slate-50 p-4 rounded-lg border border-slate-200">
                    <h4 className="font-semibold text-slate-900 text-sm mb-2">Multi-Category Impact</h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm text-slate-600">
                        <div>
                            <strong>Electricity:</strong> Your usage of {kwh} kWh = ~{(kwh * (userData.uses_solar ? 0.57 : 0.82)).toFixed(1)} kg CO₂ 
                            {userData.uses_solar && " (30% solar reduction applied)"}
                        </div>
                        <div>
                            <strong>Transport:</strong> {userData.transport_mode} {userData.weekly_distance_km || 100}km/week = 
                            ~{(((userData.weekly_distance_km || 100) * 4) * 
                              (userData.transport_mode === 'Car' ? 0.12 : userData.transport_mode === 'Public' ? 0.04 : 0.0)
                              ).toFixed(1)} kg CO₂/month
                        </div>
                        <div>
                            <strong>Waste Impact:</strong> {userData.waste_type} waste handling 
                            {userData.waste_type === 'Mixed' ? ' increases' : userData.waste_type === 'Compost' ? ' reduces' : ' maintains'} 
                            overall emissions through methane/processing factors
                        </div>
                        <div>
                            <strong>Overall:</strong> Your total footprint is {(kwh * 0.82 * 12).toFixed(0)} kg CO₂/year, 
                            {kwh * 0.82 * 12 > 2400 ? ' above' : ' within'} the 2-ton climate target
                        </div>
                    </div>
                </div>
            </div>

            {/* ========== SECTION 3: INTERPRETATION NOTES ========== */}
            <div className="bg-white p-6 rounded-xl border border-slate-200 space-y-4">
                <h3 className="font-semibold text-slate-900 flex items-center text-lg">
                    <Info size={18} className="mr-2 text-blue-600" />
                    How to Use This Information
                </h3>

                <div className="space-y-3 text-sm">
                    <div className="flex gap-3">
                        <span className="text-blue-600 font-bold flex-shrink-0">1.</span>
                        <p className="text-slate-600">
                            <strong>Estimates, not exact.</strong> Your footprint is calculated from standard emission factors for India. Actual impact varies by power plant type, season, and grid efficiency.
                        </p>
                    </div>

                    <div className="flex gap-3">
                        <span className="text-blue-600 font-bold flex-shrink-0">2.</span>
                        <p className="text-slate-600">
                            <strong>Actions are prioritized, not mandatory.</strong> The Action Plan ranks recommendations by impact and feasibility. Start with "Easy Wins" before tackling hard efforts.
                        </p>
                    </div>

                    <div className="flex gap-3">
                        <span className="text-blue-600 font-bold flex-shrink-0">3.</span>
                        <p className="text-slate-600">
                            <strong>Context builds confidence.</strong> Understanding why {topContributor.toLowerCase()} is your top contributor helps you make smarter choices, not just reactive ones.
                        </p>
                    </div>

                    <div className="flex gap-3">
                        <span className="text-blue-600 font-bold flex-shrink-0">4.</span>
                        <p className="text-slate-600">
                            <strong>Small changes add up.</strong> A 10% reduction in electricity and a carpool 2 days/week can reduce your footprint by 25-30% in 6 months.
                        </p>
                    </div>

                    <div className="flex gap-3">
                        <span className="text-blue-600 font-bold flex-shrink-0">5.</span>
                        <p className="text-slate-600">
                            <strong>Your data updates context.</strong> Upload a new bill or change your habits, and this page will reflect the new context immediately.
                        </p>
                    </div>
                </div>
            </div>

            {/* ========== TRANSPARENCY ========== */}
            <div className="bg-slate-50 p-4 rounded-lg border border-slate-200 text-xs text-slate-600">
                <p>
                    <strong>Transparency Note:</strong> All calculations use public data—India's power grid emission factor (0.82 kg CO₂/kWh), standard appliance efficiency ratings, and climate science. No personal data is stored or shared.
                </p>
            </div>
        </div>
    );
};

export default Context;
