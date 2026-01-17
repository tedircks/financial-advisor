import React, { useState } from 'react';
import axios from 'axios';

const UploadPortfolio = ({ onUploadSuccess }) => {
    const [file, setFile] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [message, setMessage] = useState('');
    const [portfolioData, setPortfolioData] = useState(null);

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
        setMessage('');
    };

    const handleUpload = async () => {
        if (!file) {
            setMessage('Please select a file first.');
            return;
        }

        setUploading(true);
        const formData = new FormData();
        formData.append('file', file);

        try {
            // Check if backend URL is configured, defaulting to localhost:8000
            const backendUrl = 'http://localhost:8000';
            const response = await axios.post(`${backendUrl}/upload-portfolio`, formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });

            setMessage(`Success: ${response.data.message}`);
            setPortfolioData(response.data);
            setFile(null);
            if (onUploadSuccess) {
                onUploadSuccess(response.data.portfolio_id);
            }
        } catch (error) {
            console.error(error);
            setMessage(`Error: ${error.response?.data?.detail || error.message}`);
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="p-4">
            <div className="flex flex-col gap-4">
                <input
                    type="file"
                    accept=".xlsx, .xls, .csv"
                    onChange={handleFileChange}
                    className="block w-full text-sm text-gray-500
                        file:mr-4 file:py-2 file:px-4
                        file:rounded-full file:border-0
                        file:text-sm file:font-semibold
                        file:bg-blue-50 file:text-blue-700
                        hover:file:bg-blue-100"
                />

                <button
                    onClick={handleUpload}
                    disabled={uploading}
                    className={`px-4 py-2 rounded-md text-white font-medium transition-colors
                        ${uploading
                            ? 'bg-gray-400 cursor-not-allowed'
                            : 'bg-blue-600 hover:bg-blue-700'}`}
                >
                    {uploading ? 'Uploading...' : 'Upload File'}
                </button>
            </div>

            {message && (
                <div className={`mt-4 p-3 rounded-md text-sm ${message.startsWith('Success') ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                    {message}
                </div>
            )}
        </div>
    );
};

export default UploadPortfolio;
