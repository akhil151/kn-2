import React from 'react';
import { useApp } from '../context/AppContext';
import StatCard from '../components/StatCard';
import { Zap, Truck, Trash2, Wind, AlertCircle } from 'lucide-react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

const Dashboard = () => {
    const { results, loading, userData } = useApp();

    if (loading) return <div className="p-10 text-center text-slate-500">Calculating Impact...</div>;
    if (!results) return <div className="p-10 text-center">No data. Please set inputs or upload bill.</div>;

    // Data for Chart
    const chartData = [
        { name: 'Electricity', value: results.breakdown.electricity, color: '#3b82f6' }, // Blue
        { name: 'AC Usage', value: results.breakdown.ac_impact, color: '#0ea5e9' },    // Sky
        { name: 'Transport', value: results.breakdown.transport, color: '#f59e0b' },    // Amber
        { name: 'Waste', value: results.breakdown.waste, color: '#10b981' },           // Emerald
    ].filter(d => d.value > 0);

    return (
        <div className="space-y-6">
            <header>
                <h2 className="text-2xl font-bold text-slate-800">Impact Dashboard</h2>
                <p className="text-slate-500">Your environmental footprint summary.</p>
            </header>

            {/* AI Insight Banner */}
            {results.ai_insight && (
                <div className="bg-gradient-to-r from-indigo-500 to-purple-600 text-white p-4 rounded-xl shadow-md flex items-start space-x-3">
                    <div className="bg-white/20 p-2 rounded-full">
                        <Wind size={20} />
                    </div>
                    <div>
                        <h4 className="font-semibold text-sm uppercase tracking-wider opacity-90">AI Analyst Insight</h4>
                        <p className="mt-1 font-medium">{results.ai_insight}</p>
                    </div>
                </div>
            )}

            {/* Stats Grid - Enhanced */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                <StatCard
                    title="Total Emissions"
                    value={results.total_emissions_kg}
                    unit="kg CO2"
                    icon={AlertCircle}
                    color="rose"
                    subtext="Monthly Estimate"
                />
                <StatCard
                    title="Electricity"
                    value={results.breakdown.electricity}
                    unit="kg CO2"
                    icon={Zap}
                    color="blue"
                    subtext={userData.uses_solar ? "Solar Enabled" : "Grid Only"}
                />
                <StatCard
                    title="Transport"
                    value={results.breakdown.transport}
                    unit="kg CO2"
                    icon={Truck}
                    color="amber"
                    subtext={`${userData.transport_mode} • ${userData.weekly_distance_km || 100}km/wk`}
                />
                <StatCard
                    title="Top Contributor"
                    value={results.top_contributor}
                    icon={AlertCircle}
                    color="purple"
                    subtext="Focus here!"
                />
            </div>

            {/* Secondary Stats */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-white p-4 rounded-xl border border-slate-200">
                    <h4 className="font-semibold text-slate-700 text-sm">AC Impact</h4>
                    <p className="text-lg font-bold text-slate-900">{results.breakdown.ac_impact} kg CO2</p>
                    <p className="text-xs text-slate-500">{userData.ac_hours}hrs/day usage</p>
                </div>
                <div className="bg-white p-4 rounded-xl border border-slate-200">
                    <h4 className="font-semibold text-slate-700 text-sm">Waste Impact</h4>
                    <p className="text-lg font-bold text-slate-900">{userData.waste_type}</p>
                    <p className="text-xs text-slate-500">
                        {userData.waste_type === 'Mixed' ? '+10% emissions' : 
                         userData.waste_type === 'Compost' ? '-5% emissions' : 'Neutral'}
                    </p>
                </div>
                <div className="bg-white p-4 rounded-xl border border-slate-200">
                    <h4 className="font-semibold text-slate-700 text-sm">Solar Status</h4>
                    <p className="text-lg font-bold text-slate-900">{userData.uses_solar ? 'Active' : 'None'}</p>
                    <p className="text-xs text-slate-500">
                        {userData.uses_solar ? '30% reduction applied' : 'Potential savings available'}
                    </p>
                </div>
            </div>

            {/* Chart */}
            <div className="bg-white p-6 rounded-xl border border-slate-100 shadow-sm">
                <h3 className="text-lg font-semibold mb-4">Emission Breakdown</h3>
                <div className="h-64 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                            <Pie
                                data={chartData}
                                cx="50%"
                                cy="50%"
                                innerRadius={60}
                                outerRadius={80}
                                paddingAngle={5}
                                dataKey="value"
                            >
                                {chartData.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={entry.color} />
                                ))}
                            </Pie>
                            <Tooltip />
                            <Legend />
                        </PieChart>
                    </ResponsiveContainer>
                </div>
            </div>
        </div>
    );
};

export default Dashboard;
