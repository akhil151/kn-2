import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { LayoutDashboard, Upload, ListChecks, TrendingUp, CloudSun, User, LogOut, Settings, Building2 } from 'lucide-react';
import clsx from 'clsx';
import { useApp } from '../context/AppContext';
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
    const navigate = useNavigate();
    const { user, isAuthenticated, handleLogout } = useApp();
    const [showUserMenu, setShowUserMenu] = useState(false);

    const handleLogoutClick = () => {
        handleLogout();
        setShowUserMenu(false);
        navigate('/');
    };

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

                {/* Authentication Section */}
                <div className="absolute bottom-4 left-4 right-4">
                    {isAuthenticated ? (
                        <div className="relative">
                            <button
                                onClick={() => setShowUserMenu(!showUserMenu)}
                                className="w-full flex items-center space-x-3 p-3 bg-slate-50 rounded-lg hover:bg-slate-100 transition-colors"
                            >
                                <div className="w-8 h-8 bg-green-500 rounded-full flex items-center justify-center">
                                    {user?.user_type === 'organization' ? (
                                        <Building2 size={16} className="text-white" />
                                    ) : (
                                        <User size={16} className="text-white" />
                                    )}
                                </div>
                                <div className="flex-1 text-left">
                                    <div className="text-sm font-medium text-gray-900">
                                        {user?.organization_name || user?.email}
                                    </div>
                                    <div className="text-xs text-gray-500">
                                        {user?.user_type === 'organization' 
                                            ? `${user?.member_count} members` 
                                            : 'Individual'
                                        }
                                    </div>
                                </div>
                            </button>

                            {/* User Menu Dropdown */}
                            {showUserMenu && (
                                <div className="absolute bottom-full left-0 right-0 mb-2 bg-white rounded-lg shadow-lg border border-gray-200 py-2">
                                    <div className="px-4 py-2 border-b border-gray-100">
                                        <div className="text-sm font-medium text-gray-900">{user?.email}</div>
                                        <div className="text-xs text-gray-500 capitalize">{user?.user_type}</div>
                                    </div>
                                    <button
                                        onClick={handleLogoutClick}
                                        className="w-full flex items-center space-x-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                                    >
                                        <LogOut size={16} />
                                        <span>Sign out</span>
                                    </button>
                                </div>
                            )}
                        </div>
                    ) : (
                        <div className="space-y-2">
                            <Link
                                to="/login"
                                className="w-full flex items-center justify-center px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors text-sm font-medium"
                            >
                                Sign In
                            </Link>
                            <Link
                                to="/signup"
                                className="w-full flex items-center justify-center px-4 py-2 border border-green-600 text-green-600 rounded-lg hover:bg-green-50 transition-colors text-sm font-medium"
                            >
                                Create Account
                            </Link>
                        </div>
                    )}
                </div>
            </aside>

            {/* Mobile Header (Hidden on Desktop) */}
            <div className="md:hidden fixed top-0 w-full bg-white border-b z-20 px-4 py-3 flex justify-between items-center">
                <div className="flex items-center space-x-2">
                    <img src={logo} alt="Impact Tracker Logo" className="w-6 h-6" />
                    <span className="font-bold text-accent">Impact Tracker</span>
                </div>
                {/* Authentication for mobile */}
                {isAuthenticated ? (
                    <button
                        onClick={() => setShowUserMenu(!showUserMenu)}
                        className="w-8 h-8 bg-green-500 rounded-full flex items-center justify-center"
                    >
                        {user?.user_type === 'organization' ? (
                            <Building2 size={16} className="text-white" />
                        ) : (
                            <User size={16} className="text-white" />
                        )}
                    </button>
                ) : (
                    <Link
                        to="/login"
                        className="text-green-600 font-medium text-sm"
                    >
                        Sign In
                    </Link>
                )}
            </div>

            {/* Mobile user menu overlay */}
            {showUserMenu && (
                <div className="md:hidden fixed inset-0 z-30 bg-black bg-opacity-50" onClick={() => setShowUserMenu(false)}>
                    <div className="fixed top-16 right-4 bg-white rounded-lg shadow-lg border border-gray-200 py-2 min-w-[200px]">
                        {isAuthenticated && (
                            <>
                                <div className="px-4 py-2 border-b border-gray-100">
                                    <div className="text-sm font-medium text-gray-900">{user?.email}</div>
                                    <div className="text-xs text-gray-500 capitalize">{user?.user_type}</div>
                                </div>
                                <button
                                    onClick={handleLogoutClick}
                                    className="w-full flex items-center space-x-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                                >
                                    <LogOut size={16} />
                                    <span>Sign out</span>
                                </button>
                            </>
                        )}
                    </div>
                </div>
            )}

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
