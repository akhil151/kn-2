import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { Upload as UploadIcon, FileText, CheckCircle, AlertTriangle } from 'lucide-react';
import { uploadBill } from '../api';
import { useNavigate } from 'react-router-dom';

const UploadPage = () => {
    const { userData, updateUserData } = useApp();
    const navigate = useNavigate();
    const [file, setFile] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [message, setMessage] = useState(null);

    // Local state for edits before saving
    const [formData, setFormData] = useState(userData);

    const handleFileChange = async (e) => {
        const selected = e.target.files[0];
        if (!selected) return;
        setFile(selected);
        setUploading(true);
        setMessage({ type: 'info', text: 'Extracting data from bill...' });

        try {
            const res = await uploadBill(selected);
            if (res.success && res.data) {
                // Extract kWh and cost from response
                const newValues = {
                    electricity_kwh: res.data.kwh || formData.electricity_kwh,
                    electricity_cost: res.data.cost || formData.electricity_cost  // Keep existing if not found
                };
                setFormData(prev => ({ ...prev, ...newValues }));
                
                // Show success or partial success message
                const msg = res.data.cost 
                    ? 'Bill data extracted successfully! Please verify and save.'
                    : 'Electricity usage extracted! Please enter the bill cost and save.';
                setMessage({ type: 'success', text: msg });
                console.log('[UPLOAD] ✅ Extraction successful:', res.data);
            } else {
                setMessage({ type: 'warning', text: 'Extraction failed. Please enter manually.' });
            }
        } catch (error) {
            // Handle 400 error from backend when extraction fails
            let errorMsg = 'Unable to extract bill data. Please enter manually.';
            
            if (error.response?.data?.detail) {
                // If detail is a string, use it directly
                if (typeof error.response.data.detail === 'string') {
                    errorMsg = error.response.data.detail;
                }
                // If detail is an array (validation errors), format it
                else if (Array.isArray(error.response.data.detail)) {
                    errorMsg = error.response.data.detail.map(err => err.msg || JSON.stringify(err)).join(', ');
                }
                // If detail is an object, try to extract message
                else if (typeof error.response.data.detail === 'object') {
                    errorMsg = error.response.data.detail.msg || JSON.stringify(error.response.data.detail);
                }
            }
            
            setMessage({ type: 'warning', text: errorMsg });
            console.log('[UPLOAD] ❌ Extraction failed:', error.response?.data);
        } finally {
            setUploading(false);
        }
    };

    const handleSave = () => {
        updateUserData(formData);
        navigate('/dashboard');
    };

    return (
        <div className="max-w-2xl mx-auto space-y-8">
            <header>
                <h2 className="text-2xl font-bold text-slate-800">Update Data</h2>
                <p className="text-slate-500">Upload your electricity bill or enter details manually.</p>
            </header>

            {/* Upload Area */}
            <div className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center hover:bg-slate-50 transition-colors relative">
                <input
                    type="file"
                    accept="application/pdf,image/*"
                    onChange={handleFileChange}
                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                    disabled={uploading}
                />
                <div className="flex flex-col items-center space-y-3">
                    <div className="bg-blue-100 p-3 rounded-full text-blue-600">
                        {uploading ? <div className="animate-spin h-6 w-6 border-2 border-blue-600 border-t-transparent rounded-full" /> : <UploadIcon size={24} />}
                    </div>
                    <div>
                        <p className="font-medium text-slate-700">Click to upload Bill (PDF/Image)</p>
                        <p className="text-sm text-slate-400">AI will extract consumption & cost</p>
                    </div>
                </div>
            </div>

            {/* Message Banner */}
            {message && (
                <div className={`p-4 rounded-lg flex items-center space-x-2 text-sm ${message.type === 'success' ? 'bg-green-50 text-green-700' :
                        message.type === 'error' ? 'bg-red-50 text-red-700' :
                            'bg-blue-50 text-blue-700'
                    }`}>
                    {message.type === 'success' ? <CheckCircle size={16} /> : <AlertTriangle size={16} />}
                    <span>{message.text}</span>
                </div>
            )}

            {/* Form */}
            <div className="bg-white p-6 rounded-xl border border-slate-200 space-y-4">
                <h3 className="font-semibold text-slate-900">Manual Entry / Verification</h3>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                        <label className="block text-sm font-medium text-slate-700 mb-1">Electricity (kWh)</label>
                        <input
                            type="number"
                            className="w-full border rounded-lg p-2"
                            value={formData.electricity_kwh}
                            onChange={e => setFormData({ ...formData, electricity_kwh: parseFloat(e.target.value) || 0 })}
                        />
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-slate-700 mb-1">Cost (₹)</label>
                        <input
                            type="number"
                            className="w-full border rounded-lg p-2"
                            value={formData.electricity_cost}
                            onChange={e => setFormData({ ...formData, electricity_cost: parseFloat(e.target.value) || 0 })}
                        />
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-slate-700 mb-1">AC Usage (Hours/Day)</label>
                        <input
                            type="number"
                            className="w-full border rounded-lg p-2"
                            value={formData.ac_hours}
                            onChange={e => setFormData({ ...formData, ac_hours: parseFloat(e.target.value) || 0 })}
                        />
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-slate-700 mb-1">City</label>
                        <input
                            type="text"
                            className="w-full border rounded-lg p-2"
                            value={formData.city}
                            onChange={e => setFormData({ ...formData, city: e.target.value })}
                        />
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-slate-700 mb-1">Transport</label>
                        <select
                            className="w-full border rounded-lg p-2 bg-white"
                            value={formData.transport_mode}
                            onChange={e => setFormData({ ...formData, transport_mode: e.target.value })}
                        >
                            <option value="Car">Car</option>
                            <option value="Bike">Bike</option>
                            <option value="Public">Public Transport</option>
                        </select>
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-slate-700 mb-1">Weekly Distance (km)</label>
                        <input
                            type="number"
                            className="w-full border rounded-lg p-2"
                            value={formData.weekly_distance_km || 100}
                            onChange={e => setFormData({ ...formData, weekly_distance_km: parseFloat(e.target.value) || 100 })}
                            placeholder="100"
                        />
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-slate-700 mb-1">Waste Type</label>
                        <select
                            className="w-full border rounded-lg p-2 bg-white"
                            value={formData.waste_type}
                            onChange={e => setFormData({ ...formData, waste_type: e.target.value })}
                        >
                            <option value="Mixed">Mixed</option>
                            <option value="Segregated">Segregated</option>
                            <option value="Compost">Compost</option>
                        </select>
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-slate-700 mb-1">Solar Panels</label>
                        <select
                            className="w-full border rounded-lg p-2 bg-white"
                            value={formData.uses_solar ? 'yes' : 'no'}
                            onChange={e => setFormData({ ...formData, uses_solar: e.target.value === 'yes' })}
                        >
                            <option value="no">No Solar</option>
                            <option value="yes">Uses Solar</option>
                        </select>
                    </div>
                </div>

                <div className="pt-4">
                    <button
                        onClick={handleSave}
                        className="w-full bg-accent text-white font-semibold py-3 rounded-lg hover:bg-emerald-600 transition-colors"
                    >
                        Save & Analyze Impact
                    </button>
                </div>
            </div>
        </div>
    );
};

export default UploadPage;
