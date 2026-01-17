import React from 'react';
import { ArrowRight, Copy, AlertTriangle, CheckCircle, TrendingUp, TrendingDown } from 'lucide-react';

const TradeTicket = ({ onOpenDrawer }) => {
    return (
        <div className="bg-white rounded-2xl shadow-lg border border-gray-200 overflow-hidden max-w-2xl mx-auto transition-transform hover:scale-[1.02] duration-300">
            <div className="bg-green-50 px-6 py-4 flex items-center justify-between border-b border-green-100">
                <div className="flex items-center gap-3">
                    <div className="bg-green-100 p-2 rounded-lg">
                        <TrendingUp className="w-6 h-6 text-green-700" />
                    </div>
                    <div>
                        <h3 className="text-xl font-bold text-green-800">BUY MSFT</h3>
                        <p className="text-green-600 text-sm font-medium">Strong Buy • High Conviction</p>
                    </div>
                </div>
                <button
                    onClick={onOpenDrawer}
                    className="text-sm bg-white text-green-700 font-semibold px-4 py-2 rounded-lg border border-green-200 hover:bg-green-50 hover:shadow-sm transition-all shadow-sm"
                >
                    View Logic
                </button>
            </div>

            <div className="p-6">
                <div className="mb-6">
                    <h4 className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-3">Investment Thesis</h4>
                    <ul className="space-y-3">
                        <li className="flex items-start gap-2.5 text-gray-700 text-sm">
                            <CheckCircle className="w-5 h-5 text-blue-500 shrink-0" />
                            <span>Azure growth outpacing AWS in latest quarterly checks.</span>
                        </li>
                        <li className="flex items-start gap-2.5 text-gray-700 text-sm">
                            <CheckCircle className="w-5 h-5 text-blue-500 shrink-0" />
                            <span>Copilot adoption rate revised upwards by 15%.</span>
                        </li>
                        <li className="flex items-start gap-2.5 text-gray-700 text-sm">
                            <CheckCircle className="w-5 h-5 text-blue-500 shrink-0" />
                            <span>Technicals showing strong support at 200 DMA.</span>
                        </li>
                    </ul>
                </div>

                <div className="flex gap-4 p-4 bg-gray-50 rounded-xl mb-6 border border-gray-100">
                    <AlertTriangle className="w-5 h-5 text-orange-500 shrink-0" />
                    <div>
                        <h4 className="text-sm font-bold text-gray-900 mb-1">Risk Check Passed</h4>
                        <p className="text-xs text-gray-500 leading-relaxed">
                            Resulting Tech Exposure: <span className="font-semibold text-gray-900">14%</span> (within 15% limit).
                            Portfolio beta remains neutral at 1.02.
                        </p>
                    </div>
                </div>

                <div className="flex items-center justify-between pt-2">
                    <div>
                        <span className="text-xs text-gray-500 font-medium uppercase display-block mb-1">Limit Price</span>
                        <div className="text-2xl font-bold text-gray-900">$412.50</div>
                    </div>

                    <button className="flex items-center gap-2 bg-gray-900 text-white px-6 py-3 rounded-xl hover:bg-black transition-all shadow-lg hover:shadow-xl active:scale-95 group">
                        <Copy className="w-4 h-4 text-gray-400 group-hover:text-white transition-colors" />
                        <span className="font-medium">Copy Ticket</span>
                    </button>
                </div>
            </div>
        </div>
    );
};

export default TradeTicket;
