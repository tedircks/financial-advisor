import React from 'react';
import { Bell, ArrowUpRight, Shield } from 'lucide-react';

const AlertCenter = () => {
    const alerts = [
        {
            id: 1,
            type: 'signal',
            title: 'New Signal: MSFT',
            message: 'Generated BUY signal based on Azure growth data.',
            time: '12m ago',
            icon: ArrowUpRight,
            color: 'blue'
        },
        {
            id: 2,
            type: 'risk',
            title: 'Drift Warning Resolved',
            message: 'Tech allocation reduced to 14.2% after rebalance.',
            time: '2h ago',
            icon: Shield,
            color: 'green'
        },
        {
            id: 3,
            type: 'system',
            title: 'Data Stream Interrupted',
            message: 'Bloomberg terminal connection retry successful.',
            time: '4h ago',
            icon: Bell,
            color: 'yellow'
        }
    ];

    return (
        <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
            <div className="p-4 border-b border-gray-100 flex items-center justify-between bg-gray-50/50">
                <h3 className="font-bold text-gray-900 flex items-center gap-2">
                    <Bell className="w-4 h-4 text-gray-500" />
                    Alert Center
                </h3>
                <span className="text-xs font-bold text-blue-600 bg-blue-50 px-2 py-0.5 rounded-full">3 New</span>
            </div>
            <div className="divide-y divide-gray-100">
                {alerts.map((alert) => (
                    <div key={alert.id} className="p-4 hover:bg-gray-50 transition-colors flex gap-4">
                        <div className={`p-2 rounded-lg bg-${alert.color}-50 h-fit`}>
                            <alert.icon className={`w-5 h-5 text-${alert.color}-600`} />
                        </div>
                        <div>
                            <div className="flex items-center justify-between mb-1">
                                <h4 className="text-sm font-bold text-gray-900">{alert.title}</h4>
                                <span className="text-xs text-gray-400">{alert.time}</span>
                            </div>
                            <p className="text-sm text-gray-600 leading-snug">{alert.message}</p>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default AlertCenter;
