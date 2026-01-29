import React from 'react';
import { useApp } from '../context/AppContext';
import { TrendingDown, Award, Target } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line } from 'recharts';

const Progress = () => {
    const { results, progress } = useApp();

    if (!results) return <div className="p-10 text-center">No data available.</div>;

    const currentEmissions = results.total_emissions_kg || 0;
    const committedSavings = progress?.total_monthly_saving || 0;
    
    // Calculate CO2 impact of committed actions: 0.06 kg CO2 per rupee saved in electricity
    // Other actions have varying conversion rates
    const estimatedCO2Reduction = progress?.estimated_co2_reduction || (committedSavings * 0.06);
    
    const targetEmissions = Math.max(0, currentEmissions - estimatedCO2Reduction);
    const progressPercentage = currentEmissions > 0 ? Math.round((estimatedCO2Reduction / currentEmissions) * 100) : 0;

    const data = [
        { name: 'Current', emissions: currentEmissions },
        { name: 'With Actions', emissions: targetEmissions },
    ];

    const emptyState = (
        <div className="bg-slate-50 p-8 rounded-xl text-center">
            <div className="bg-slate-200 p-4 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                <Target size={32} className="text-slate-400" />
            </div>
            <h3 className="text-lg font-semibold text-slate-700 mb-2">No Actions Committed Yet</h3>
            <p className="text-slate-500">Visit the Action Plan page to commit to reducing your impact!</p>
        </div>
    );

    return (
        <div className="space-y-6">
            <header>
                <h2 className="text-2xl font-bold text-slate-800">Your Progress</h2>
                <p className="text-slate-500">Track your journey to Net Zero.</p>
            </header>

            {(!progress?.actions_count || progress.actions_count === 0) ? (
                <div className="space-y-6">
                    {emptyState}
                </div>
            ) : (
                <div className="space-y-6">
                    {/* Progress Summary Cards */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
                            <div className="flex items-center justify-between">
                                <div>
                                    <p className="text-slate-500 text-sm">Actions Committed</p>
                                    <p className="text-3xl font-bold text-slate-900">{progress?.actions_count || 0}</p>
                                </div>
                                <Target size={32} className="text-emerald-500" />
                            </div>
                        </div>

                        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
                            <div className="flex items-center justify-between">
                                <div>
                                    <p className="text-slate-500 text-sm">Monthly Savings</p>
                                    <p className="text-3xl font-bold text-slate-900">₹{Math.round(committedSavings)}</p>
                                </div>
                                <TrendingDown size={32} className="text-blue-500" />
                            </div>
                        </div>

                        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
                            <div className="flex items-center justify-between">
                                <div>
                                    <p className="text-slate-500 text-sm">Estimated CO₂ Reduction</p>
                                    <p className="text-3xl font-bold text-slate-900">{Math.round(estimatedCO2Reduction)}kg</p>
                                </div>
                                <Award size={32} className="text-green-500" />
                            </div>
                        </div>
                    </div>

                    {/* Chart */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
                            <h3 className="font-semibold mb-4 text-slate-900">Impact Trajectory</h3>
                            <div className="h-64">
                                <ResponsiveContainer width="100%" height="100%">
                                    <BarChart data={data}>
                                        <CartesianGrid strokeDasharray="3 3" vertical={false} />
                                        <XAxis dataKey="name" />
                                        <YAxis />
                                        <Tooltip />
                                        <Bar dataKey="emissions" fill="#10b981" radius={[4, 4, 0, 0]} barSize={50} />
                                    </BarChart>
                                </ResponsiveContainer>
                            </div>
                        </div>

                        <div className="bg-indigo-600 text-white p-8 rounded-xl flex flex-col justify-center items-center text-center shadow-lg">
                            <div className="bg-white/20 p-4 rounded-full mb-4">
                                <Award size={40} className="text-yellow-300" />
                            </div>
                            <h3 className="text-3xl font-bold mb-2">{progressPercentage}%</h3>
                            <p className="text-indigo-100">
                                of your current emissions can be eliminated with committed actions.
                            </p>
                        </div>
                    </div>

                    {/* Committed Actions List */}
                    <div className="bg-white p-6 rounded-xl border border-slate-200">
                        <h3 className="font-semibold text-slate-900 mb-4">Your Commitments</h3>
                        <div className="space-y-2">
                            {progress?.committed_actions?.map((action, idx) => (
                                <div key={idx} className="flex items-center justify-between p-3 bg-emerald-50 rounded-lg">
                                    <span className="text-slate-700 font-medium">{action.title}</span>
                                    <span className="text-emerald-600 font-bold">₹{Math.round(action.monthly_saving)}/mo</span>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default Progress;
