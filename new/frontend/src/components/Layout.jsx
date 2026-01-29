import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { LayoutDashboard, Upload, ListChecks, TrendingUp, CloudSun } from 'lucide-react';
import clsx from 'clsx';
import logo from '../assets/logo.svg';

const NavItem = ({ to, icon: Icon, label, current }) => (
    <Link
        to={to}
        className={clsx(
            "flex items-center space-x-2 px-4 py-3 rounded-lg transition-colors",
            current === to ? "bg-accent/10 text-accent font-medium" : "text-slate-500 hover:bg-slate-100"
        )}
    >
        <Icon size={20} />
        <span>{label}</span>
    </Link>
);

const Layout = ({ children }) => {
    const location = useLocation();

    return (
        <div className="flex min-h-screen bg-[#F8FAFC]">
            {/* Sidebar */}
            <aside className="w-64 bg-white border-r border-slate-200 fixed h-full hidden md:block z-10">
                <div className="p-6">
                    <div className="flex items-center space-x-3">
                        <img src={logo} alt="Impact Tracker Logo" className="w-10 h-10" />
                        <h1 className="text-xl font-bold bg-gradient-to-r from-emerald-500 to-teal-600 bg-clip-text text-transparent">
                            Impact Tracker
                        </h1>
                    </div>
                </div>
                <nav className="px-4 space-y-1">
                    <NavItem to="/dashboard" icon={LayoutDashboard} label="Dashboard" current={location.pathname} />
                    <NavItem to="/upload" icon={Upload} label="Upload Bill" current={location.pathname} />
                    <NavItem to="/plan" icon={ListChecks} label="Action Plan" current={location.pathname} />
                    <NavItem to="/progress" icon={TrendingUp} label="Progress" current={location.pathname} />
                    <NavItem to="/context" icon={CloudSun} label="Context" current={location.pathname} />
                </nav>
            </aside>

            {/* Mobile Header (Hidden on Desktop) */}
            <div className="md:hidden fixed top-0 w-full bg-white border-b z-20 px-4 py-3 flex justify-between items-center">
                <div className="flex items-center space-x-2">
                    <img src={logo} alt="Impact Tracker Logo" className="w-6 h-6" />
                    <span className="font-bold text-accent">Impact Tracker</span>
                </div>
                {/* Mobile Menu Button would go here */}
            </div>

            {/* Main Content */}
            <main className="flex-1 md:ml-64 p-6 pt-20 md:pt-6">
                <div className="max-w-5xl mx-auto">
                    {children}
                </div>
            </main>
        </div>
    );
};

export default Layout;
