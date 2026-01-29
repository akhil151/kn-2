import React, { createContext, useContext, useState, useEffect } from 'react';
import { calculateImpact, commitAction, getProgress } from '../api';

const AppContext = createContext();

export const AppProvider = ({ children }) => {
    // State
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

    // Initial load generic calculation
    useEffect(() => {
        runCalculation(userData);
        loadProgress();
    }, []);

    const runCalculation = async (data) => {
        setLoading(true);
        try {
            const res = await calculateImpact(data);
            setResults(res);
        } catch (error) {
            console.error("Calculation Failed", error);
        } finally {
            setLoading(false);
        }
    };

    const loadProgress = async () => {
        try {
            const progressData = await getProgress();
            setProgress(progressData);
        } catch (error) {
            console.error("Failed to load progress", error);
        }
    };

    const updateUserData = (newData) => {
        const updated = { ...userData, ...newData };
        setUserData(updated);
        // "After ANY change... Recompute"
        runCalculation(updated);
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
            console.error("Failed to commit action", error);
        }
    };

    return (
        <AppContext.Provider value={{ 
            userData, 
            updateUserData, 
            results, 
            loading,
            progress,
            handleCommitAction,
            loadProgress
        }}>
            {children}
        </AppContext.Provider>
    );
};

export const useApp = () => useContext(AppContext);
