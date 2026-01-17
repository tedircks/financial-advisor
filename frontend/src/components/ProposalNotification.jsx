import React, { useState } from 'react';
import { Bell, TrendingUp, ChevronRight, Check } from 'lucide-react';

const NotificationPopover = ({ onOpenDrawer, onClose }) => {
    return (
        <div className="absolute top-12 right-0 w-80 bg-white rounded-xl shadow-xl border border-gray-100 z-50 overflow-hidden animate-in fade-in zoom-in-95 duration-200">
            <div className="bg-gray-50 border-b border-gray-100 p-3 flex justify-between items-center">
                <span className="font-semibold text-gray-900 text-sm">Notifications</span>
                <span className="text-xs text-blue-600 font-medium cursor-pointer">Mark all read</span>
            </div>
            <div className="max-h-96 overflow-y-auto">
                <div className="p-4 hover:bg-gray-50 transition-colors cursor-pointer border-b border-gray-50 group" onClick={onOpenDrawer}>
                    <div className="flex gap-3">
                        <div className="bg-green-100 p-2 rounded-full h-fit shrink-0">
                            <TrendingUp className="w-4 h-4 text-green-700" />
                        </div>
                        <div>
                            <div className="flex justify-between items-start w-full">
                                <h4 className="text-sm font-bold text-gray-900">BUY MSFT</h4>
                                <span className="text-[10px] text-gray-400">2m ago</span>
                            </div>
                            <p className="text-xs text-green-600 font-medium mb-1">Strong Buy • High Conviction</p>
                            <p className="text-xs text-gray-500 line-clamp-2">
                                Azure growth outpacing AWS. Technicals showing strong support at 200 DMA.
                            </p>
                            <div className="mt-2 text-xs text-blue-600 font-medium flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                                View Analysis <ChevronRight className="w-3 h-3" />
                            </div>
                        </div>
                    </div>
                </div>

                {/* Already read item */}
                <div className="p-4 opacity-60 hover:opacity-80 transition-opacity cursor-pointer">
                    <div className="flex gap-3">
                        <div className="bg-gray-100 p-2 rounded-full h-fit shrink-0">
                            <Check className="w-4 h-4 text-gray-500" />
                        </div>
                        <div>
                            <div className="flex justify-between items-start w-full">
                                <h4 className="text-sm font-semibold text-gray-900">Portfolio Rebalanced</h4>
                                <span className="text-[10px] text-gray-400">1h ago</span>
                            </div>
                            <p className="text-xs text-gray-500">
                                Automatic rebalancing completed successfully.
                            </p>
                        </div>
                    </div>
                </div>
            </div>
            <div className="bg-gray-50 border-t border-gray-100 p-2 text-center">
                <button className="text-xs text-gray-500 font-medium hover:text-gray-900">View History</button>
            </div>
        </div>
    )
}

const ProposalNotification = ({ onOpenDrawer }) => {
    const [showPopover, setShowPopover] = useState(false);

    return (
        <div className="relative">
            <button
                onClick={() => setShowPopover(!showPopover)}
                className={`p-2 rounded-full transition-all relative ${showPopover ? 'bg-gray-200 text-gray-900' : 'bg-white text-gray-500 hover:bg-gray-100'}`}
            >
                <Bell className="w-6 h-6" />
                <span className="absolute top-0 right-0 w-3 h-3 bg-red-500 border-2 border-white rounded-full"></span>
            </button>

            {showPopover && (
                <NotificationPopover
                    onOpenDrawer={() => {
                        onOpenDrawer();
                        setShowPopover(false);
                    }}
                    onClose={() => setShowPopover(false)}
                />
            )}
        </div>
    );
};

export default ProposalNotification;
