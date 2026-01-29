import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8001';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const uploadBill = async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    
    // Override Content-Type to let browser set multipart/form-data with boundary
    const response = await api.post('/upload', formData, {
        headers: {
            'Content-Type': 'multipart/form-data'
        }
    });
    return response.data;
};

export const calculateImpact = async (data) => {
    const response = await api.post('/calculate', data);
    return response.data;
};

export const commitAction = async (actionId, actionTitle, monthlySaving) => {
    const response = await api.post('/action/commit', {
        action_id: actionId,
        action_title: actionTitle,
        monthly_saving: monthlySaving
    });
    return response.data;
};

export const getProgress = async () => {
    const response = await api.get('/actions/progress');
    return response.data;
};

export default api;
