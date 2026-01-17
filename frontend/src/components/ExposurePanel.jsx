import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Treemap, ResponsiveContainer, Tooltip } from 'recharts';
import { Layers, RefreshCw, Eye, EyeOff, AlertCircle, X, ChevronDown, ChevronUp } from 'lucide-react';

const SECTOR_COLORS = {
    'Technology': '#3B82F6',
    'Healthcare': '#10B981',
    'Financial Services': '#F59E0B',
    'Consumer Cyclical': '#EF4444',
    'Communication Services': '#8B5CF6',
    'Industrials': '#EC4899',
    'Consumer Defensive': '#06B6D4',
    'Energy': '#84CC16',
    'Utilities': '#F97316',
    'Real Estate': '#14B8A6',
    'Basic Materials': '#A855F7',
    'Cash': '#6B7280',
    'Individual Stocks': '#374151',
    'Unknown': '#9CA3AF'
};

const getColorForSector = (sector) => {
    return SECTOR_COLORS[sector] || '#6366F1';
};

// Custom treemap content renderer
const CustomTreemapContent = ({ root, depth, x, y, width, height, index, name, value }) => {
    if (depth !== 1) return null;

    const fontSize = Math.max(10, Math.min(14, width / 8));
    const showLabel = width > 40 && height > 30;
    const showValue = width > 60 && height > 45;

    return (
        <g>
            <rect
                x={x}
                y={y}
                width={width}
                height={height}
                style={{
                    fill: getColorForSector(name),
                    stroke: '#fff',
                    strokeWidth: 2,
                    cursor: 'pointer',
                }}
                rx={4}
            />
            {showLabel && (
                <text
                    x={x + width / 2}
                    y={y + height / 2 - (showValue ? 8 : 0)}
                    textAnchor="middle"
                    dominantBaseline="middle"
                    fill="#fff"
                    fontSize={fontSize}
                    fontWeight="600"
                    style={{ textShadow: '0 1px 2px rgba(0,0,0,0.3)' }}
                >
                    {name.length > width / 8 ? name.slice(0, Math.floor(width / 8)) + '...' : name}
                </text>
            )}
            {showValue && (
                <text
                    x={x + width / 2}
                    y={y + height / 2 + 12}
                    textAnchor="middle"
                    dominantBaseline="middle"
                    fill="rgba(255,255,255,0.9)"
                    fontSize={fontSize - 2}
                >
                    {value.toFixed(1)}%
                </text>
            )}
        </g>
    );
};

const ExposurePanel = ({ portfolioId = 1, selectedAccount }) => {
    const [sectorData, setSectorData] = useState(null);
    const [stockData, setStockData] = useState(null);
    const [refreshStatus, setRefreshStatus] = useState(null);
    const [loading, setLoading] = useState(true);
    const [refreshing, setRefreshing] = useState(false);
    const [error, setError] = useState('');
    const [lookThrough, setLookThrough] = useState(true);
    const [showRefreshBanner, setShowRefreshBanner] = useState(false);
    const [activeTab, setActiveTab] = useState('sectors'); // 'sectors' or 'stocks'
    const [expanded, setExpanded] = useState(true);

    // Fetch ETF refresh status
    const fetchRefreshStatus = async () => {
        try {
            const response = await axios.get(`http://localhost:8000/api/etf/refresh-status?portfolio_id=${portfolioId}`);
            setRefreshStatus(response.data);
            setShowRefreshBanner(response.data.stale_count > 0);
        } catch (err) {
            console.error('Failed to fetch refresh status:', err);
        }
    };

    // Fetch exposure data
    const fetchExposureData = async () => {
        setLoading(true);
        try {
            const accountQuery = selectedAccount ? `&account=${encodeURIComponent(selectedAccount)}` : '';

            const [sectorResponse, stockResponse] = await Promise.all([
                axios.get(`http://localhost:8000/api/exposure/sectors?portfolio_id=${portfolioId}&look_through=${lookThrough}${accountQuery}`),
                axios.get(`http://localhost:8000/api/exposure/stocks?portfolio_id=${portfolioId}&look_through=${lookThrough}&top_n=25${accountQuery}`)
            ]);

            setSectorData(sectorResponse.data);
            setStockData(stockResponse.data);
            setError('');
        } catch (err) {
            setError('Failed to fetch exposure data. Click refresh to load ETF data.');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    // Refresh ETF data from API
    const handleRefresh = async () => {
        setRefreshing(true);
        try {
            await axios.post(`http://localhost:8000/api/etf/refresh?portfolio_id=${portfolioId}`, {
                force: false
            });
            setShowRefreshBanner(false);
            await fetchExposureData();
            await fetchRefreshStatus();
        } catch (err) {
            setError('Failed to refresh ETF data');
            console.error(err);
        } finally {
            setRefreshing(false);
        }
    };

    useEffect(() => {
        fetchRefreshStatus();
        fetchExposureData();
    }, [portfolioId, selectedAccount, lookThrough]);

    // Prepare treemap data
    const sectorTreemapData = sectorData?.sectors?.map(s => ({
        name: s.name,
        size: s.value,
        value: s.value
    })) || [];

    const stockTreemapData = stockData?.stocks?.map(s => ({
        name: s.ticker,
        fullName: s.name,
        size: s.weight,
        value: s.weight,
        dollarValue: s.value
    })) || [];

    if (loading && !sectorData) {
        return (
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mb-6">
                <div className="flex items-center gap-3">
                    <div className="animate-spin rounded-full h-5 w-5 border-2 border-blue-500 border-t-transparent"></div>
                    <span className="text-gray-600">Loading exposure data...</span>
                </div>
            </div>
        );
    }

    return (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden mb-6">
            {/* Header */}
            <div className="p-4 border-b border-gray-100">
                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <Layers className="w-5 h-5 text-indigo-500" />
                        <h3 className="font-bold text-gray-900">Portfolio Exposure</h3>
                        <button
                            onClick={() => setExpanded(!expanded)}
                            className="p-1 hover:bg-gray-100 rounded"
                        >
                            {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                        </button>
                    </div>

                    <div className="flex items-center gap-3">
                        {/* Look-through toggle */}
                        <button
                            onClick={() => setLookThrough(!lookThrough)}
                            className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${lookThrough
                                    ? 'bg-indigo-100 text-indigo-700'
                                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                                }`}
                        >
                            {lookThrough ? <Eye className="w-4 h-4" /> : <EyeOff className="w-4 h-4" />}
                            {lookThrough ? 'Look-Through' : 'ETF-Level'}
                        </button>

                        {/* Tab switcher */}
                        <div className="flex bg-gray-100 rounded-lg p-1">
                            <button
                                onClick={() => setActiveTab('sectors')}
                                className={`px-3 py-1 text-xs font-medium rounded-md transition-colors ${activeTab === 'sectors'
                                        ? 'bg-white text-gray-900 shadow-sm'
                                        : 'text-gray-500 hover:text-gray-700'
                                    }`}
                            >
                                Sectors
                            </button>
                            <button
                                onClick={() => setActiveTab('stocks')}
                                className={`px-3 py-1 text-xs font-medium rounded-md transition-colors ${activeTab === 'stocks'
                                        ? 'bg-white text-gray-900 shadow-sm'
                                        : 'text-gray-500 hover:text-gray-700'
                                    }`}
                            >
                                Stocks
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            {/* Refresh Banner */}
            {showRefreshBanner && expanded && (
                <div className="px-4 py-3 bg-amber-50 border-b border-amber-100 flex items-center justify-between">
                    <div className="flex items-center gap-2 text-amber-800">
                        <AlertCircle className="w-4 h-4" />
                        <span className="text-sm">
                            {refreshStatus?.stale_count} ETF(s) need data refresh
                            {refreshStatus?.stale_etfs?.[0]?.days_old &&
                                ` (${refreshStatus.stale_etfs[0].days_old}+ days old)`
                            }
                        </span>
                    </div>
                    <div className="flex items-center gap-2">
                        <button
                            onClick={handleRefresh}
                            disabled={refreshing}
                            className="flex items-center gap-1 px-3 py-1 bg-amber-600 text-white text-sm font-medium rounded-md hover:bg-amber-700 disabled:opacity-50"
                        >
                            <RefreshCw className={`w-3 h-3 ${refreshing ? 'animate-spin' : ''}`} />
                            {refreshing ? 'Refreshing...' : 'Refresh Now'}
                        </button>
                        <button
                            onClick={() => setShowRefreshBanner(false)}
                            className="p-1 hover:bg-amber-100 rounded"
                        >
                            <X className="w-4 h-4 text-amber-600" />
                        </button>
                    </div>
                </div>
            )}

            {/* Content */}
            {expanded && (
                <div className="p-4">
                    {error ? (
                        <div className="text-center py-8">
                            <AlertCircle className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                            <p className="text-gray-500 mb-4">{error}</p>
                            <button
                                onClick={handleRefresh}
                                disabled={refreshing}
                                className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50"
                            >
                                <RefreshCw className={`w-4 h-4 inline mr-2 ${refreshing ? 'animate-spin' : ''}`} />
                                Load ETF Data
                            </button>
                        </div>
                    ) : (
                        <>
                            {activeTab === 'sectors' && (
                                <div>
                                    <ResponsiveContainer width="100%" height={300}>
                                        <Treemap
                                            data={sectorTreemapData}
                                            dataKey="size"
                                            aspectRatio={4 / 3}
                                            stroke="#fff"
                                            content={<CustomTreemapContent />}
                                        >
                                            <Tooltip
                                                content={({ payload }) => {
                                                    if (!payload || !payload[0]) return null;
                                                    const data = payload[0].payload;
                                                    return (
                                                        <div className="bg-gray-900 text-white px-3 py-2 rounded-lg shadow-lg text-sm">
                                                            <p className="font-semibold">{data.name}</p>
                                                            <p className="text-gray-300">{data.value?.toFixed(2)}% of portfolio</p>
                                                        </div>
                                                    );
                                                }}
                                            />
                                        </Treemap>
                                    </ResponsiveContainer>
                                    <p className="text-xs text-gray-500 text-center mt-2">
                                        {lookThrough ? 'Showing underlying sector exposure through ETFs' : 'Showing ETF-level allocation'}
                                    </p>
                                </div>
                            )}

                            {activeTab === 'stocks' && (
                                <div>
                                    <ResponsiveContainer width="100%" height={300}>
                                        <Treemap
                                            data={stockTreemapData}
                                            dataKey="size"
                                            aspectRatio={4 / 3}
                                            stroke="#fff"
                                            content={({ x, y, width, height, name, value }) => {
                                                if (width < 10 || height < 10) return null;
                                                const showLabel = width > 35 && height > 25;
                                                return (
                                                    <g>
                                                        <rect
                                                            x={x}
                                                            y={y}
                                                            width={width}
                                                            height={height}
                                                            style={{
                                                                fill: `hsl(${(name?.charCodeAt(0) || 0) * 15 % 360}, 65%, 55%)`,
                                                                stroke: '#fff',
                                                                strokeWidth: 1,
                                                            }}
                                                            rx={3}
                                                        />
                                                        {showLabel && (
                                                            <text
                                                                x={x + width / 2}
                                                                y={y + height / 2}
                                                                textAnchor="middle"
                                                                dominantBaseline="middle"
                                                                fill="#fff"
                                                                fontSize={Math.max(9, Math.min(12, width / 5))}
                                                                fontWeight="600"
                                                            >
                                                                {name}
                                                            </text>
                                                        )}
                                                    </g>
                                                );
                                            }}
                                        >
                                            <Tooltip
                                                content={({ payload }) => {
                                                    if (!payload || !payload[0]) return null;
                                                    const data = payload[0].payload;
                                                    return (
                                                        <div className="bg-gray-900 text-white px-3 py-2 rounded-lg shadow-lg text-sm">
                                                            <p className="font-semibold">{data.name}</p>
                                                            <p className="text-gray-300 text-xs">{data.fullName}</p>
                                                            <p className="text-gray-300">{data.value?.toFixed(2)}% of portfolio</p>
                                                            {data.dollarValue && (
                                                                <p className="text-green-400">${data.dollarValue.toLocaleString()}</p>
                                                            )}
                                                        </div>
                                                    );
                                                }}
                                            />
                                        </Treemap>
                                    </ResponsiveContainer>
                                    <p className="text-xs text-gray-500 text-center mt-2">
                                        {lookThrough
                                            ? `Top ${stockData?.stocks?.length || 0} stocks (of ${stockData?.total_stocks || 0} total) across all holdings`
                                            : 'Showing direct holdings only'
                                        }
                                    </p>
                                </div>
                            )}
                        </>
                    )}
                </div>
            )}
        </div>
    );
};

export default ExposurePanel;
