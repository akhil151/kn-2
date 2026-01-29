import React, { createContext, useContext, useState, useEffect } from 'react';
import { calculateImpact, commitAction, getProgress, getCurrentUser, getToken, logoutUser } from '../api';

const AppContext = createContext();

export const AppProvider = ({ children }) => {
    // Authentication State
    const [user, setUser] = useState(null);
    const [isAuthenticated, setIsAuthenticated] = useState(false);
    const [authLoading, setAuthLoading] = useState(true);

    // App State
    const [userData, setUserData] = useState({
        electricity_kwh: 0,
        electricity_cost: 0,
        ac_hours: 0,
        transport_mode: 'Car',
        waste_type: 'Mixed',
        city: 'Mumbai',
        weekly_distance_km: 100.0,  // New field
        uses_solar: false           // New field
    });

    const [results, setResults] = useState(null);
    const [loading, setLoading] = useState(false);
    const [progress, setProgress] = useState({
        committed_actions: [],
        actions_count: 0,
        total_monthly_saving: 0,
        estimated_co2_reduction: 0
    });

    // Check authentication status on app load
    useEffect(() => {
        checkAuthStatus();
    }, []);

    // Initial load generic calculation
    useEffect(() => {
        if (!authLoading) {
            runCalculation(userData);
            loadProgress();
        }
    }, [authLoading]);

    const checkAuthStatus = async () => {
        const token = getToken();
        if (token) {
            try {
                const userData = await getCurrentUser();
                setUser(userData);
                setIsAuthenticated(true);
            } catch (error) {
                // Token invalid or expired
                console.log("Auth check failed, user not logged in");
                logoutUser();
                setUser(null);
                setIsAuthenticated(false);
            }
        } else {
            setIsAuthenticated(false);
            setUser(null);
        }
        setAuthLoading(false);
    };

    const handleAuthSuccess = (userData) => {
        setUser(userData);
        setIsAuthenticated(true);
        // Refresh calculations with user context
        runCalculation(userData);
        loadProgress();
    };

    const handleLogout = () => {
        logoutUser();
        setUser(null);
        setIsAuthenticated(false);
        // Keep app functional for anonymous users
        runCalculation(userData);
        loadProgress();
    };

    const runCalculation = async (data) => {
        setLoading(true);
        try {
            const res = await calculateImpact(data);
            setResults(res);
        } catch (error) {
            console.error("Calculation Failed:", error);
            
            // Show user-friendly error message but don't break the UI
            setResults({
                total_emissions_kg: 0,
                breakdown: {
                    electricity: 0,
                    transport: 0,
                    waste: 0,
                    ac_impact: 0
                },
                top_contributor: "Unknown",
                recommendations: [],
                ai_insight: "Unable to calculate impact at the moment. Please check your internet connection and try again.",
                weather_context: null,
                error: true
            });
        } finally {
            setLoading(false);
        }
    };

    const loadProgress = async () => {
        try {
            const progressData = await getProgress();
            setProgress(progressData);
        } catch (error) {
            console.error("Failed to load progress:", error);
            
            // Keep existing progress or set defaults
            if (!progress.committed_actions.length) {
                setProgress({
                    committed_actions: [],
                    actions_count: 0,
                    total_monthly_saving: 0,
                    estimated_co2_reduction: 0
                });
            }
        }
    };

    const updateUserData = (newData) => {
        const updated = { ...userData, ...newData };
        setUserData(updated);
        
        // Debounce calculations to avoid excessive API calls
        setTimeout(() => {
            runCalculation(updated);
        }, 300);
    };

    const handleCommitAction = async (actionId, actionTitle, monthlySaving) => {
        try {
            const response = await commitAction(actionId, actionTitle, monthlySaving);
            if (response.success) {
                setProgress({
                    committed_actions: response.committed_actions,
                    actions_count: response.actions_count,
                    total_monthly_saving: response.total_monthly_saving,
                    estimated_co2_reduction: response.total_monthly_saving * 0.06
                });
                console.log(`✓ Action committed: ${actionTitle}`);
            }
        } catch (error) {
            console.error("Failed to commit action:", error);
            
            // Show user feedback but don't break the UI
            alert("Unable to commit action at the moment. Please try again later.");
        }
    };

    return (
        <AppContext.Provider value={{ 
            // Data & calculations
            userData, 
            updateUserData, 
            results, 
            loading,
            progress,
            handleCommitAction,
            loadProgress,
            
            // Authentication
            user,
            isAuthenticated,
            authLoading,
            handleAuthSuccess,
            handleLogout,
            checkAuthStatus
        }}>
            {children}
        </AppContext.Provider>
    );
};

export const useApp = () => useContext(AppContext);
