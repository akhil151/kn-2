import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8001';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Token management
export const getToken = () => localStorage.getItem('authToken');
export const setToken = (token) => localStorage.setItem('authToken', token);
export const removeToken = () => localStorage.removeItem('authToken');

// Request interceptor to add auth token
api.interceptors.request.use(
    (config) => {
        const token = getToken();
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Response interceptor to handle auth errors
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            // Token expired or invalid - remove token but don't redirect
            // Let components handle this gracefully
            console.log('Authentication expired, continuing anonymously');
            removeToken();
        }
        
        // Log error for debugging but don't block the application
        if (error.response?.data?.detail) {
            console.warn('API Error:', error.response.data.detail);
        }
        
        return Promise.reject(error);
    }
);

// ========================================
// AUTHENTICATION ENDPOINTS
// ========================================

export const signupUser = async (userData) => {
    const response = await api.post('/auth/signup', userData);
    const { access_token, user } = response.data;
    setToken(access_token);
    return { user, token: access_token };
};

export const loginUser = async (credentials) => {
    const response = await api.post('/auth/login', credentials);
    const { access_token, user } = response.data;
    setToken(access_token);
    return { user, token: access_token };
};

export const getCurrentUser = async () => {
    const response = await api.get('/auth/me');
    return response.data;
};

export const logoutUser = () => {
    removeToken();
};

// ========================================
// EXISTING ENDPOINTS (Updated)
// ========================================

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
