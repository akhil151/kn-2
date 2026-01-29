import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Leaf, Globe } from 'lucide-react';
import logo from '../assets/logo.svg';

const Landing = () => {
    return (
        <div className="min-h-screen bg-slate-900 text-white overflow-hidden relative">
            {/* Background Gradient */}
            <div className="absolute top-0 left-0 w-full h-full bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-emerald-900/40 via-slate-900 to-slate-900"></div>

            <div className="relative z-10 container mx-auto px-6 py-20 flex flex-col items-center justify-center min-h-screen text-center">
                <div className="mb-6 p-4 bg-white/10 rounded-full backdrop-blur-sm">
                    <img src={logo} alt="Impact Tracker Logo" className="w-16 h-16" />
                </div>

                <h1 className="text-5xl md:text-7xl font-bold tracking-tight mb-6 bg-gradient-to-br from-white to-slate-400 bg-clip-text text-transparent">
                    Outcome-Driven <br /> Impact Tracker
                </h1>

                <p className="text-xl md:text-2xl text-slate-300 max-w-2xl mb-10 leading-relaxed">
                    Stop guessing. Start acting. <br />
                    A precision decision-support system to minimize your environmental footprint.
                </p>

                <div className="flex flex-col md:flex-row gap-4">
                    <Link to="/upload" className="group bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold py-4 px-8 rounded-full transition-all flex items-center text-lg">
                        Start Analysis
                        <ArrowRight className="ml-2 group-hover:translate-x-1 transition-transform" />
                    </Link>
                    <Link to="/dashboard" className="bg-white/10 hover:bg-white/20 text-white font-medium py-4 px-8 rounded-full transition-all backdrop-blur-sm">
                        View Demo Data
                    </Link>
                </div>

                <div className="mt-20 grid grid-cols-1 md:grid-cols-3 gap-8 text-slate-400 text-sm">
                    <div className="flex flex-col items-center">
                        <Globe className="mb-2 text-emerald-400" />
                        <span>Real-time Weather Context</span>
                    </div>
                    <div className="flex flex-col items-center">
                        <Leaf className="mb-2 text-emerald-400" />
                        <span>AI-Powered Recommendations</span>
                    </div>
                    <div className="flex flex-col items-center">
                        <ArrowRight className="mb-2 text-emerald-400" />
                        <span>Actionable Outcomes</span>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Landing;
