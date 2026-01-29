import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { BadgeCheck, Zap, ArrowRight, AlertTriangle, Check } from 'lucide-react';
import clsx from 'clsx';

const ActionPlan = () => {
    const { results, handleCommitAction, progress } = useApp();
    const [committedIds, setCommittedIds] = useState(new Set(
        progress?.committed_actions?.map(a => a.action_id) || []
    ));

    if (!results) return <div className="p-10 text-center">No analysis yet. Please upload bill or enter data.</div>;

    const recommendations = results.recommendations || [];

    const handleCommit = async (rec) => {
        if (!committedIds.has(rec.id)) {
            await handleCommitAction(rec.id, rec.title, rec.cost_saving);
            setCommittedIds(new Set([...committedIds, rec.id]));
        }
    };

    return (
        <div className="space-y-6">
            <header>
                <h2 className="text-2xl font-bold text-slate-800">Action Plan</h2>
                <p className="text-slate-500">Prioritized steps to reduce your footprint and save money.</p>
            </header>

            {progress?.actions_count > 0 && (
                <div className="bg-emerald-50 p-4 rounded-lg border border-emerald-200">
                    <p className="text-emerald-700 font-medium">
                        ✓ {progress.actions_count} action{progress.actions_count > 1 ? 's' : ''} committed • Saving ₹{Math.round(progress.total_monthly_saving)}/month
                    </p>
                </div>
            )}

            <div className="space-y-4">
                {recommendations.length === 0 && (
                    <div className="bg-green-50 p-6 rounded-xl text-green-700">
                        Awesome! Your footprint is already minimal. No high-impact actions needed.
                    </div>
                )}

                {recommendations.map((rec, index) => {
                    const isCommitted = committedIds.has(rec.id);
                    return (
                        <div 
                            key={index} 
                            className={clsx(
                                "bg-white p-6 rounded-xl border-2 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4 transition-colors",
                                isCommitted 
                                    ? "border-emerald-400 bg-emerald-50" 
                                    : "border-slate-200 hover:border-emerald-500"
                            )}
                        >
                            <div className="flex-1">
                                <div className="flex items-center space-x-2 mb-2">
                                    <h3 className="text-lg font-bold text-slate-900">{rec.title}</h3>
                                    {rec.impact === 'High' && (
                                        <span className="bg-rose-100 text-rose-700 text-xs px-2 py-0.5 rounded-full font-bold">HIGH IMPACT</span>
                                    )}
                                    {rec.effort === 'Easy' && (
                                        <span className="bg-emerald-100 text-emerald-700 text-xs px-2 py-0.5 rounded-full font-bold">EASY WIN</span>
                                    )}
                                    {isCommitted && (
                                        <span className="bg-emerald-100 text-emerald-700 text-xs px-2 py-0.5 rounded-full font-bold flex items-center">
                                            <Check size={12} className="mr-1" /> COMMITTED
                                        </span>
                                    )}
                                </div>
                                <p className="text-slate-600 mb-2">{rec.description}</p>
                                <div className="flex items-center space-x-4 text-sm font-medium">
                                    <span className="text-emerald-600 flex items-center"><Zap size={16} className="mr-1" /> Save ₹{Math.round(rec.cost_saving)} / year</span>
                                    <span className={clsx(
                                        "px-2 py-0.5 rounded text-xs",
                                        rec.effort === 'Hard' ? "bg-slate-100 text-slate-500" : "bg-blue-50 text-blue-600"
                                    )}>
                                        Effort: {rec.effort}
                                    </span>
                                </div>
                            </div>
                            <div>
                                <button 
                                    onClick={() => handleCommit(rec)}
                                    disabled={isCommitted}
                                    className={clsx(
                                        "flex items-center space-x-2 px-4 py-2 rounded-lg transition font-medium",
                                        isCommitted
                                            ? "bg-emerald-600 text-white cursor-default"
                                            : "bg-slate-900 text-white hover:bg-slate-700"
                                    )}
                                >
                                    <span>{isCommitted ? "Done" : "Commit"}</span>
                                    <ArrowRight size={16} />
                                </button>
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
};

export default ActionPlan;
