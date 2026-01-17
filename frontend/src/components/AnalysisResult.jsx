import React, { useState } from 'react';
import axios from 'axios';

const AnalysisResult = ({ portfolioId, selectedAccount }) => {
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState('');

    const runAnalysis = async () => {
        setLoading(true);
        setError('');
        try {
            const query = selectedAccount && selectedAccount !== 'All' ? `?account=${encodeURIComponent(selectedAccount)}` : '';
            const response = await axios.post(`http://localhost:8000/run-analysis/${portfolioId}${query}`);
            setResult(response.data);
        } catch (err) {
            setError('Analysis failed: ' + (err.response?.data?.detail || err.message));
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="mt-8 max-w-4xl mx-auto">
            <div className="text-center mb-6">
                <button
                    onClick={runAnalysis}
                    disabled={loading}
                    className={`px-6 py-3 rounded-full text-lg font-bold shadow-lg transition-transform transform hover:scale-105 
                        ${loading
                            ? 'bg-purple-300 cursor-wait'
                            : 'bg-gradient-to-r from-purple-600 to-indigo-600 text-white hover:from-purple-700 hover:to-indigo-700'}`}
                >
                    {loading ? 'Running Agents...' : 'Run Daily Pulse Analysis'}
                </button>
            </div>

            {error && (
                <div className="p-4 bg-red-100 text-red-700 rounded-lg mb-6">
                    {error}
                </div>
            )}

            {result && (
                <div className="space-y-6">
                    {/* Macro Section */}
                    <div className="bg-white p-6 rounded-xl shadow-md border border-gray-100">
                        <h3 className="text-xl font-bold text-gray-800 mb-3 flex items-center">
                            🌍 Macro Context
                            <span className={`ml-3 px-3 py-1 rounded-full text-xs font-uppercase 
                                ${result.macro_context?.condition === 'BULL' ? 'bg-green-100 text-green-800' :
                                    result.macro_context?.condition === 'BEAR' ? 'bg-red-100 text-red-800' : 'bg-yellow-100 text-yellow-800'}`}>
                                {result.macro_context?.condition}
                            </span>
                        </h3>
                        <p className="text-gray-600 italic">"{result.macro_context?.summary}"</p>
                        <p className="mt-2 text-sm text-gray-500">Bias: {result.macro_context?.sector_bias}</p>
                    </div>

                    {/* Proposed Trades */}
                    <div className="bg-white p-6 rounded-xl shadow-md border border-gray-100">
                        <h3 className="text-xl font-bold text-gray-800 mb-4">🎫 Proposed Trade Tickets</h3>

                        {result.proposed_trades?.length === 0 ? (
                            <p className="text-gray-500">No trades recommended today.</p>
                        ) : (
                            <div className="grid gap-4 md:grid-cols-2">
                                {result.proposed_trades?.map((trade, idx) => (
                                    <div key={idx} className="border border-indigo-100 rounded-lg p-4 bg-indigo-50 relative overflow-hidden">
                                        <div className="absolute top-0 right-0 p-2 opacity-10 text-6xl font-black text-indigo-900">
                                            {trade.ticker}
                                        </div>
                                        <div className="relative z-10">
                                            <div className="flex justify-between items-start">
                                                <div>
                                                    <h4 className="text-2xl font-bold text-indigo-900">{trade.ticker}</h4>
                                                    <span className={`inline-block px-2 py-1 rounded text-xs font-bold mt-1
                                                        ${trade.action === 'BUY' ? 'bg-green-200 text-green-800' : 'bg-red-200 text-red-800'}`}>
                                                        {trade.action}
                                                    </span>
                                                </div>
                                                <div className="text-right">
                                                    <p className="text-lg font-mono font-bold">{trade.quantity}</p>
                                                    <p className="text-xs text-gray-500">Shares</p>
                                                </div>
                                            </div>
                                            <div className="mt-4 pt-3 border-t border-indigo-200">
                                                <p className="text-sm text-indigo-800">Why: {trade.reason}</p>
                                            </div>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
};

export default AnalysisResult;
