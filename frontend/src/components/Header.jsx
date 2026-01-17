import React, { useState, useEffect, useRef } from 'react';
import { ShieldAlert, Bell, ChevronDown, Check } from 'lucide-react';
import AlertCenter from './AlertCenter';
import axios from 'axios';

const Header = ({ selectedAccount, onSelectAccount, refreshTrigger }) => {
    const [showNotifications, setShowNotifications] = useState(false);
    const [accounts, setAccounts] = useState([]);
    const [showAccountDropdown, setShowAccountDropdown] = useState(false);
    const dropdownRef = useRef(null);

    // Stats State
    const [totalEquity, setTotalEquity] = useState(0);
    const [drift, setDrift] = useState(0);

    // Close dropdown when clicking outside
    useEffect(() => {
        const handleClickOutside = (event) => {
            if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
                setShowAccountDropdown(false);
            }
        };
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    // Fetch Accounts and Current Stats
    useEffect(() => {
        const fetchData = async () => {
            try {
                // Fetch Accounts
                const accRes = await axios.get('http://localhost:8000/accounts');
                setAccounts(['All', ...accRes.data]);

                // Fetch Holdings for Stats (based on current selection)
                const holdingsRes = await axios.get(`http://localhost:8000/holdings?account=${selectedAccount || 'All'}`);
                const holdings = holdingsRes.data;

                // Calculate Totals
                const equity = holdings.reduce((sum, h) => sum + (h.current_value || 0), 0);
                setTotalEquity(equity);

                // MOCK Drift Calculation
                setDrift(4.2);

            } catch (error) {
                console.error("Failed to fetch header data", error);
            }
        };

        fetchData();
    }, [selectedAccount, refreshTrigger]);

    return (
        <header className="bg-white/80 backdrop-blur-md border-b border-gray-200 h-14 px-4 lg:px-6 flex items-center justify-between sticky top-0 z-20 transition-all duration-300">
            <div className="flex items-center gap-3 lg:gap-4">
                <h1 className="text-lg font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-700 to-indigo-700">
                    Global Portfolio
                </h1>

                {/* Account Dropdown Selector */}
                <div className="relative" ref={dropdownRef}>
                    <button
                        onClick={() => setShowAccountDropdown(!showAccountDropdown)}
                        className="flex items-center gap-2 px-3 py-1.5 bg-gray-100 hover:bg-gray-200 rounded-lg text-sm font-medium text-gray-700 transition-colors border border-gray-200"
                    >
                        <span className="max-w-[180px] truncate">{selectedAccount}</span>
                        <ChevronDown className={`w-4 h-4 transition-transform ${showAccountDropdown ? 'rotate-180' : ''}`} />
                    </button>

                    {showAccountDropdown && (
                        <div className="absolute top-full left-0 mt-2 w-64 bg-white rounded-lg shadow-xl border border-gray-200 py-1 z-30 max-h-80 overflow-y-auto">
                            {accounts.map(acc => (
                                <button
                                    key={acc}
                                    onClick={() => {
                                        onSelectAccount(acc);
                                        setShowAccountDropdown(false);
                                    }}
                                    className={`w-full text-left px-4 py-2.5 text-sm hover:bg-gray-50 transition-colors flex items-center justify-between
                                        ${selectedAccount === acc ? 'bg-blue-50 text-blue-700' : 'text-gray-700'}`}
                                >
                                    <span className="truncate">{acc}</span>
                                    {selectedAccount === acc && <Check className="w-4 h-4 text-blue-600 flex-shrink-0" />}
                                </button>
                            ))}
                        </div>
                    )}
                </div>
            </div>

            <div className="flex items-center gap-3 lg:gap-6">
                {/* Total Equity */}
                <div className="flex items-center gap-2">
                    <span className="hidden sm:inline text-sm text-gray-500">Equity</span>
                    <span className="text-base font-bold text-gray-900">
                        ${totalEquity.toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 })}
                    </span>
                </div>

                {/* Drift Indicator */}
                <div className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 bg-yellow-50 rounded-md border border-yellow-200">
                    <ShieldAlert className="w-3.5 h-3.5 text-yellow-600" />
                    <span className="text-sm font-medium text-yellow-700">{drift}%</span>
                </div>

                {/* Notification Bell */}
                <div className="relative">
                    <button
                        onClick={() => setShowNotifications(!showNotifications)}
                        className="p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-full transition-colors relative"
                    >
                        <Bell className="w-5 h-5" />
                        <span className="absolute top-2 right-2 w-2 h-2 bg-red-500 rounded-full border border-white"></span>
                    </button>

                    {/* Alert Center Dropdown */}
                    {showNotifications && (
                        <div className="absolute right-0 mt-2 w-80 sm:w-96 z-50">
                            <AlertCenter />
                        </div>
                    )}
                </div>
            </div>
        </header>
    );
};

export default Header;
