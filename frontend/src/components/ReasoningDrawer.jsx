import React, { useState } from 'react';
import { X, MessageSquare, ExternalLink, Zap } from 'lucide-react';

const ReasoningDrawer = ({ isOpen, onClose }) => {
    const [simulationQuery, setSimulationQuery] = useState('');

    return (
        <>
            {/* Backdrop */}
            <div
                className={`fixed inset-0 bg-black/20 backdrop-blur-sm z-40 transition-opacity duration-300 ${isOpen ? 'opacity-100' : 'opacity-0 pointer-events-none'}`}
                onClick={onClose}
            />

            {/* Drawer */}
            <div className={`fixed inset-y-0 right-0 w-full max-w-lg bg-white shadow-2xl transform transition-transform duration-300 ease-out z-50 flex flex-col ${isOpen ? 'translate-x-0' : 'translate-x-full'}`}>

                {/* Header */}
                <div className="px-6 py-5 border-b border-gray-100 flex items-center justify-between bg-white">
                    <div className="flex items-center gap-3">
                        <div className="p-2 bg-blue-50 rounded-lg">
                            <Zap className="w-5 h-5 text-blue-600" />
                        </div>
                        <div>
                            <h2 className="text-lg font-bold text-gray-900">Agent Reasoning</h2>
                            <p className="text-xs text-gray-500">Gemini 3 Pro • Context Window Analysis</p>
                        </div>
                    </div>
                    <button
                        onClick={onClose}
                        className="p-2 hover:bg-gray-100 rounded-full text-gray-400 hover:text-gray-600 transition-colors"
                    >
                        <X className="w-5 h-5" />
                    </button>
                </div>

                {/* Content */}
                <div className="flex-1 overflow-y-auto p-6 space-y-8">

                    {/* Section 1: Conflict Resolution */}
                    <div>
                        <h3 className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-4 flex items-center gap-2">
                            <MessageSquare className="w-3 h-3" />
                            Conflict Resolution
                        </h3>
                        <div className="bg-gray-50 rounded-xl p-4 border border-gray-200">
                            <div className="flex items-start gap-3 mb-4 last:mb-0">
                                <div className="w-6 h-6 rounded-full bg-red-100 flex items-center justify-center shrink-0 text-xs font-bold text-red-600">S</div>
                                <div>
                                    <span className="text-xs font-bold text-gray-700 block mb-1">Sentiment Agent (Bearish)</span>
                                    <p className="text-sm text-gray-600 leading-relaxed">
                                        "Social volume dropped 12% week-over-week. Sentiment skewing neutral on Reddit threads regarding AI monetization."
                                    </p>
                                </div>
                            </div>
                            <div className="h-px bg-gray-200 my-4" />
                            <div className="flex items-start gap-3">
                                <div className="w-6 h-6 rounded-full bg-blue-100 flex items-center justify-center shrink-0 text-xs font-bold text-blue-600">A</div>
                                <div>
                                    <span className="text-xs font-bold text-gray-700 block mb-1">Analyst (Bullish) - <span className="text-green-600">WINNER</span></span>
                                    <p className="text-sm text-gray-600 leading-relaxed">
                                        "While retail chatter is quiet, institutional accumulation is up. Q3 capex guidance implies massive infrastructure build-out, benefiting Azure."
                                    </p>
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Section 2: Data Sources */}
                    <div>
                        <h3 className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-4 flex items-center gap-2">
                            <ExternalLink className="w-3 h-3" />
                            Citations
                        </h3>
                        <div className="space-y-2">
                            <a href="#" className="block p-3 rounded-lg hover:bg-blue-50 border border-transparent hover:border-blue-100 transition-all group">
                                <div className="text-sm font-medium text-blue-600 group-hover:underline mb-1 truncate">
                                    MSFT Earnings Call Transcript Q3 2025
                                </div>
                                <div className="text-xs text-gray-500">Source: Thomson Reuters • 2 hours ago</div>
                            </a>
                            <a href="#" className="block p-3 rounded-lg hover:bg-blue-50 border border-transparent hover:border-blue-100 transition-all group">
                                <div className="text-sm font-medium text-blue-600 group-hover:underline mb-1 truncate">
                                    Gartner Report: Cloud Infrastructure Market Share
                                </div>
                                <div className="text-xs text-gray-500">Source: Gartner Knowledge Base • 1 day ago</div>
                            </a>
                        </div>
                    </div>

                    {/* Section 3: Simulator */}
                    <div>
                        <h3 className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-4">"What If?" Simulator</h3>
                        <div className="relative">
                            <input
                                type="text"
                                value={simulationQuery}
                                onChange={(e) => setSimulationQuery(e.target.value)}
                                placeholder="Ask: 'What if interest rates rise by 50bps?'"
                                className="w-full bg-white border border-gray-200 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 shadow-sm"
                            />
                            <button className="absolute right-2 top-2 p-1.5 bg-gray-100 rounded-lg text-gray-400 hover:text-gray-600 transition-colors">
                                <Zap className="w-4 h-4" />
                            </button>
                        </div>
                    </div>

                </div>
            </div>
        </>
    );
};

export default ReasoningDrawer;
