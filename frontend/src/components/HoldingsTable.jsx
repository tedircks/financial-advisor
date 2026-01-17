import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { ArrowUp, ArrowDown } from 'lucide-react';

const HoldingsTable = ({ selectedAccount, refreshTrigger }) => {
    const [holdings, setHoldings] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const fetchHoldings = async () => {
            setLoading(true);
            try {
                // Determine filter query
                const accountQuery = selectedAccount ? `?account=${selectedAccount}` : '';
                const response = await axios.get(`http://localhost:8000/holdings${accountQuery}`);
                setHoldings(response.data);
                setError('');
            } catch (err) {
                setError('Failed to fetch holdings');
                console.error(err);
            } finally {
                setLoading(false);
            }
        };

        fetchHoldings();
    }, [selectedAccount, refreshTrigger]);

    if (loading) return <div className="text-center p-4">Loading holdings...</div>;
    if (error) return <div className="text-red-500 p-4">{error}</div>;

    return (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
            <div className="p-6 border-b border-gray-100">
                <h3 className="text-lg font-bold text-gray-900">Portfolio Holdings</h3>
            </div>
            <div className="overflow-x-auto">
                <table className="w-full text-left text-sm text-gray-600">
                    <thead className="bg-gray-50 text-xs uppercase font-medium text-gray-500">
                        <tr>
                            <th className="px-6 py-4">Ticker</th>
                            {selectedAccount !== 'All' && <th className="px-6 py-4">Account</th>}
                            <th className="px-6 py-4 text-right">Shares</th>
                            <th className="px-6 py-4 text-right">Avg Cost</th>
                            <th className="px-6 py-4 text-right">Current Price</th>
                            <th className="px-6 py-4 text-right">Total Value</th>
                            <th className="px-6 py-4 text-right">Total Gain/Loss ($)</th>
                            <th className="px-6 py-4 text-right">Total Gain/Loss (%)</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100">
                        {holdings.map((h, idx) => {
                            const isPositive = (h.total_gain_loss_dollar || 0) >= 0;
                            return (
                                <tr key={idx} className="hover:bg-gray-50 transition-colors">
                                    <td className="px-6 py-4 font-bold text-gray-900">{h.ticker}</td>
                                    {selectedAccount !== 'All' && (
                                        <td className="px-6 py-4 text-sm text-gray-500">{h.account_name}</td>
                                    )}
                                    <td className="px-6 py-4 text-right">{h.quantity.toLocaleString()}</td>
                                    <td className="px-6 py-4 text-right">${h.avg_cost.toFixed(2)}</td>
                                    <td className="px-6 py-4 text-right">{h.current_price ? `$${h.current_price.toFixed(2)}` : '-'}</td>
                                    <td className="px-6 py-4 text-right font-medium text-gray-900">
                                        {h.current_value ? `$${h.current_value.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` : '-'}
                                    </td>
                                    <td className={`px-6 py-4 text-right font-bold ${isPositive ? 'text-green-600' : 'text-red-600'}`}>
                                        {h.total_gain_loss_dollar ? `$${h.total_gain_loss_dollar.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` : '-'}
                                    </td>
                                    <td className={`px-6 py-4 text-right font-bold ${isPositive ? 'text-green-600' : 'text-red-600'}`}>
                                        <div className="flex items-center justify-end gap-1">
                                            {h.total_gain_loss_percent ? (
                                                <>
                                                    {isPositive ? <ArrowUp className="w-3 h-3" /> : <ArrowDown className="w-3 h-3" />}
                                                    {Math.abs(h.total_gain_loss_percent).toFixed(2)}%
                                                </>
                                            ) : '-'}
                                        </div>
                                    </td>
                                </tr>
                            );
                        })}
                        {holdings.length === 0 && (
                            <tr>
                                <td colSpan="7" className="px-6 py-8 text-center text-gray-500">
                                    No holdings found.
                                </td>
                            </tr>
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    );
};

export default HoldingsTable;
