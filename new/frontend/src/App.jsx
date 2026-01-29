import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import Layout from './components/Layout';
import Landing from './pages/Landing';
import Login from './pages/Login';
import Signup from './pages/Signup';
import Dashboard from './pages/Dashboard';
import UploadPage from './pages/Upload';
import ActionPlan from './pages/ActionPlan';
import Progress from './pages/Progress';
import Context from './pages/Context';

function App() {
    return (
        <AppProvider>
            <Router>
                <Routes>
                    <Route path="/" element={<Landing />} />
                    <Route path="/login" element={<Login />} />
                    <Route path="/signup" element={<Signup />} />
                    <Route path="/dashboard" element={<Layout><Dashboard /></Layout>} />
                    <Route path="/upload" element={<Layout><UploadPage /></Layout>} />
                    <Route path="/plan" element={<Layout><ActionPlan /></Layout>} />
                    <Route path="/progress" element={<Layout><Progress /></Layout>} />
                    <Route path="/context" element={<Layout><Context /></Layout>} />
                </Routes>
            </Router>
        </AppProvider>
    );
}

export default App;
