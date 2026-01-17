import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import { AlertTriangle, TrendingUp, PieChartIcon, BarChart3 } from 'lucide-react';

const COLORS = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899', '#06B6D4', '#84CC16'];

const AnalyticsPanel = ({ portfolioId = 1, selectedAccount }) => {
    const [analytics, setAnalytics] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [allocationView, setAllocationView] = useState('asset_class'); // 'asset_class' or 'sector'

    useEffect(() => {
        const fetchAnalytics = async () => {
            setLoading(true);
            try {
                const accountQuery = selectedAccount ? `?account=${encodeURIComponent(selectedAccount)}` : '';
                const response = await axios.get(`http://localhost:8000/portfolio/${portfolioId}/analytics${accountQuery}`);
                setAnalytics(response.data);
                setError('');
            } catch (err) {
                setError('Failed to fetch analytics');
                console.error(err);
            } finally {
                setLoading(false);
            }
        };

        fetchAnalytics();
    }, [portfolioId, selectedAccount]);

    if (loading) {
        return (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                {[1, 2, 3].map(i => (
                    <div key={i} className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 animate-pulse">
                        <div className="h-4 bg-gray-200 rounded w-1/3 mb-4"></div>
                        <div className="h-32 bg-gray-100 rounded"></div>
                    </div>
                ))}
            </div>
        );
    }

    if (error) {
        return <div className="text-red-500 p-4 bg-red-50 rounded-xl mb-8">{error}</div>;
    }

    // Prepare allocation data for chart
    const allocationData = analytics?.allocation?.[allocationView]
        ? Object.entries(analytics.allocation[allocationView]).map(([name, value]) => ({
            name: name || 'Unknown',
            value: parseFloat((value * 100).toFixed(1))
        }))
        : [];

    const concentrationData = analytics?.concentration?.top_holdings || [];
    const top10Weight = analytics?.concentration?.top_10_weight || 0;
    const riskMetrics = analytics?.risk_metrics || {};

    return (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            {/* Allocation Card */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
                <div className="p-4 border-b border-gray-100 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <PieChartIcon className="w-5 h-5 text-blue-500" />
                        <h3 className="font-bold text-gray-900">Allocation</h3>
                    </div>
                    <div className="flex bg-gray-100 rounded-lg p-1">
                        <button
                            onClick={() => setAllocationView('asset_class')}
                            className={`px-3 py-1 text-xs font-medium rounded-md transition-colors ${allocationView === 'asset_class'
                                ? 'bg-white text-gray-900 shadow-sm'
                                : 'text-gray-500 hover:text-gray-700'
                                }`}
                        >
                            Class
                        </button>
                        <button
                            onClick={() => setAllocationView('sector')}
                            className={`px-3 py-1 text-xs font-medium rounded-md transition-colors ${allocationView === 'sector'
                                ? 'bg-white text-gray-900 shadow-sm'
                                : 'text-gray-500 hover:text-gray-700'
                                }`}
                        >
                            Sector
                        </button>
                    </div>
                </div>
                <div className="p-4">
                    <ResponsiveContainer width="100%" height={180}>
                        <PieChart>
                            <Pie
                                data={allocationData}
                                cx="50%"
                                cy="50%"
                                innerRadius={45}
                                outerRadius={70}
                                paddingAngle={2}
                                dataKey="value"
                            >
                                {allocationData.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                ))}
                            </Pie>
                            <Tooltip formatter={(value) => `${value}%`} />
                            <Legend
                                layout="vertical"
                                align="right"
                                verticalAlign="middle"
                                formatter={(value, entry) => (
                                    <span className="text-xs text-gray-600">{value}</span>
                                )}
                            />
                        </PieChart>
                    </ResponsiveContainer>
                </div>
            </div>

            {/* Concentration Card */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
                <div className="p-4 border-b border-gray-100 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <BarChart3 className="w-5 h-5 text-purple-500" />
                        <h3 className="font-bold text-gray-900">Concentration</h3>
                    </div>
                    <span className="px-2 py-1 bg-purple-100 text-purple-700 text-xs font-bold rounded-full">
                        Top 10: {(top10Weight * 100).toFixed(0)}%
                    </span>
                </div>
                <div className="p-4 space-y-2 max-h-[200px] overflow-y-auto">
                    {concentrationData.slice(0, 7).map((holding, idx) => (
                        <div key={idx} className="flex items-center gap-3">
                            <span className="text-xs font-mono text-gray-500 w-4">{idx + 1}</span>
                            <div className="flex-1">
                                <div className="flex justify-between text-xs mb-1">
                                    <span className="font-medium text-gray-800 truncate max-w-[80px]">
                                        {holding.ticker}
                                    </span>
                                    <span className="text-gray-500">
                                        {(holding.weight * 100).toFixed(1)}%
                                    </span>
                                </div>
                                <div className="w-full bg-gray-100 rounded-full h-1.5">
                                    <div
                                        className="h-1.5 rounded-full"
                                        style={{
                                            width: `${Math.min(holding.weight * 100 * 4, 100)}%`,
                                            backgroundColor: COLORS[idx % COLORS.length]
                                        }}
                                    ></div>
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            </div>

            {/* Risk Metrics Card */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
                <div className="p-4 border-b border-gray-100 flex items-center gap-2">
                    <TrendingUp className="w-5 h-5 text-green-500" />
                    <h3 className="font-bold text-gray-900">Risk Metrics</h3>
                </div>
                <div className="p-6">
                    <div className="text-center">
                        <p className="text-xs uppercase tracking-wider text-gray-500 mb-2">Portfolio Beta</p>
                        {riskMetrics.beta !== null && riskMetrics.beta !== undefined ? (
                            <p className="text-4xl font-bold text-gray-900">
                                {riskMetrics.beta.toFixed(2)}
                            </p>
                        ) : (
                            <div className="flex flex-col items-center gap-2">
                                <AlertTriangle className="w-8 h-8 text-amber-400" />
                                <p className="text-sm text-gray-500">Unavailable</p>
                                <p className="text-xs text-gray-400 text-center">
                                    {riskMetrics.note || 'Data pending'}
                                </p>
                            </div>
                        )}
                        {riskMetrics.benchmark && (
                            <p className="text-xs text-gray-400 mt-2">
                                vs {riskMetrics.benchmark} ({riskMetrics.period})
                            </p>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default AnalyticsPanel;
