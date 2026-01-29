import React from 'react';
import clsx from 'clsx';

const StatCard = ({ title, value, unit, icon: Icon, subtext, color = "blue", loading }) => {
    const colorStyles = {
        blue: "bg-blue-50 text-blue-600",
        emerald: "bg-emerald-50 text-emerald-600",
        amber: "bg-amber-50 text-amber-600",
        rose: "bg-rose-50 text-rose-600",
    };

    return (
        <div className="bg-white p-6 rounded-xl border border-slate-100 shadow-sm hover:shadow-md transition-shadow">
            <div className="flex justify-between items-start mb-4">
                <div>
                    <h3 className="text-sm font-medium text-slate-500 uppercase tracking-wide">{title}</h3>
                    {loading ? (
                        <div className="h-8 w-24 bg-slate-100 animate-pulse rounded mt-1"></div>
                    ) : (
                        <div className="mt-1 flex items-baseline space-x-1">
                            <span className="text-2xl font-bold text-slate-900">{value}</span>
                            {unit && <span className="text-sm text-slate-500 font-medium">{unit}</span>}
                        </div>
                    )}
                </div>
                <div className={clsx("p-2 rounded-lg", colorStyles[color] || colorStyles.blue)}>
                    {Icon && <Icon size={20} />}
                </div>
            </div>
            {subtext && <p className="text-xs text-slate-400">{subtext}</p>}
        </div>
    );
};

export default StatCard;
