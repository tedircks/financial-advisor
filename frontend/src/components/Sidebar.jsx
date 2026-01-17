import React, { useState, useRef, useEffect } from 'react';
import {
    Activity, Brain, Globe, Shield, Calculator, TrendingUp, Layers,
    Upload, Send, User, Bot, Loader2, ChevronLeft, ChevronRight,
    Paperclip, CheckCircle2, Zap, MessageSquarePlus
} from 'lucide-react';
import ReactMarkdown from 'react-markdown';

// Define all agents with their metadata
const AGENTS = [
    { id: 'orchestrator', name: 'Orchestrator', icon: Layers, color: 'emerald', description: 'Team coordinator' },
    { id: 'analyst', name: 'Investment Analyst', icon: TrendingUp, color: 'blue', description: 'Stock analysis' },
    { id: 'macro', name: 'Macro Sentiment', icon: Globe, color: 'purple', description: 'Market trends' },
    { id: 'risk', name: 'Risk Manager', icon: Shield, color: 'amber', description: 'Trade approval' },
    { id: 'tax', name: 'Tax Harvester', icon: Calculator, color: 'rose', description: 'Tax optimization' },
    { id: 'portfolio', name: 'Portfolio Manager', icon: Brain, color: 'cyan', description: 'Workflow runner' },
];

// Map tool names to agent IDs for activity display
const TOOL_TO_AGENT = {
    // Database tools → Orchestrator (these are its direct tools)
    'get_portfolios': 'orchestrator',
    'get_accounts': 'orchestrator',
    'get_holdings': 'orchestrator',
    'get_portfolio_summary': 'orchestrator',
    // Research tool → Orchestrator
    'google_search': 'orchestrator',
    // Agent invocation tools → Respective specialist agents
    'call_investment_analyst': 'analyst',
    'call_macro_analyst': 'macro',
    'call_risk_manager': 'risk',
    'call_tax_harvester': 'tax',
};

const getColorClasses = (color, isActive) => {
    const colors = {
        emerald: { bg: 'bg-emerald-500/10', text: 'text-emerald-400', border: 'border-emerald-500/30', glow: 'shadow-emerald-500/20' },
        blue: { bg: 'bg-blue-500/10', text: 'text-blue-400', border: 'border-blue-500/30', glow: 'shadow-blue-500/20' },
        purple: { bg: 'bg-purple-500/10', text: 'text-purple-400', border: 'border-purple-500/30', glow: 'shadow-purple-500/20' },
        amber: { bg: 'bg-amber-500/10', text: 'text-amber-400', border: 'border-amber-500/30', glow: 'shadow-amber-500/20' },
        rose: { bg: 'bg-rose-500/10', text: 'text-rose-400', border: 'border-rose-500/30', glow: 'shadow-rose-500/20' },
        cyan: { bg: 'bg-cyan-500/10', text: 'text-cyan-400', border: 'border-cyan-500/30', glow: 'shadow-cyan-500/20' },
    };
    return colors[color] || colors.blue;
};

const AgentItem = ({ agent, status, collapsed }) => {
    const Icon = agent.icon;
    const colors = getColorClasses(agent.color, status === 'active');

    return (
        <div className={`
            ${collapsed ? 'p-1.5' : 'px-2 py-1.5'} 
            rounded-lg border transition-all duration-300 
            ${status === 'active'
                ? `${colors.bg} ${colors.border} shadow-lg ${colors.glow}`
                : 'bg-gray-800/30 border-gray-700/20 hover:bg-gray-800/50'
            }
            flex items-center ${collapsed ? 'justify-center' : 'gap-2'}
            cursor-default relative
        `}>
            <div className={`p-1 rounded ${status === 'active' ? colors.bg : 'bg-gray-700/30'}`}>
                <Icon className={`w-3 h-3 ${status === 'active' ? colors.text : 'text-gray-500'} ${status === 'active' ? 'animate-pulse' : ''}`} />
            </div>

            {!collapsed && (
                <div className="flex-1 min-w-0">
                    <span className={`text-[11px] font-medium ${status === 'active' ? 'text-gray-100' : 'text-gray-400'}`}>
                        {agent.name}
                    </span>
                </div>
            )}

            {status === 'active' && (
                <span className={`flex h-1.5 w-1.5 ${collapsed ? 'absolute -top-0.5 -right-0.5' : ''}`}>
                    <span className={`animate-ping absolute inline-flex h-full w-full rounded-full ${colors.text.replace('text-', 'bg-')} opacity-75`}></span>
                    <span className={`relative inline-flex rounded-full h-1.5 w-1.5 ${colors.text.replace('text-', 'bg-')}`}></span>
                </span>
            )}
        </div>
    );
};

const AgentContributions = ({ toolCalls }) => {
    if (!toolCalls || toolCalls.length === 0) return null;

    return (
        <div className="mx-2 mb-3 p-2 rounded-lg bg-gray-800/50 border border-gray-700/30">
            <div className="text-[10px] text-gray-500 uppercase tracking-wider mb-1.5 flex items-center gap-1">
                <Zap className="w-2.5 h-2.5" />
                Agent Activity
            </div>
            <div className="space-y-1">
                {toolCalls.map((call, idx) => {
                    const agentId = TOOL_TO_AGENT[call.tool] || 'orchestrator';
                    const agent = AGENTS.find(a => a.id === agentId);
                    const Icon = agent?.icon || Brain;
                    const colors = getColorClasses(agent?.color || 'blue');

                    return (
                        <div key={idx} className="flex items-start gap-1.5 text-[10px]">
                            <CheckCircle2 className={`w-3 h-3 ${colors.text} flex-shrink-0 mt-0.5`} />
                            <div>
                                <span className={`font-medium ${colors.text}`}>{call.tool}</span>
                                {call.result_preview && (
                                    <span className="text-gray-500 ml-1">— {call.result_preview}</span>
                                )}
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
};

// Error boundary for markdown rendering
class MarkdownErrorBoundary extends React.Component {
    constructor(props) {
        super(props);
        this.state = { hasError: false };
    }
    static getDerivedStateFromError() {
        return { hasError: true };
    }
    render() {
        if (this.state.hasError) {
            return <span>{this.props.fallback}</span>;
        }
        return this.props.children;
    }
}

const ChatMessage = ({ msg }) => (
    <div className={`flex gap-2.5 mb-3 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
        <div className={`flex-shrink-0 w-7 h-7 rounded-full flex items-center justify-center ${msg.role === 'user' ? 'bg-blue-600' : 'bg-emerald-600'
            }`}>
            {msg.role === 'user' ? <User className="w-3.5 h-3.5 text-white" /> : <Bot className="w-3.5 h-3.5 text-white" />}
        </div>
        <div className={`flex flex-col max-w-[85%] ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
            <span className="text-[9px] text-gray-500 mb-0.5 px-1">
                {msg.role === 'user' ? 'You' : 'Orchestrator'}
            </span>
            <div className={`rounded-2xl px-3 py-2 text-sm leading-relaxed ${msg.role === 'user'
                ? 'bg-blue-600 text-white rounded-tr-sm'
                : 'bg-gray-800/80 border border-gray-700/50 text-gray-200 rounded-tl-sm'
                }`}>
                <MarkdownErrorBoundary fallback={msg.content}>
                    <div className="prose prose-sm prose-invert max-w-none [&>p]:mb-2 [&>p:last-child]:mb-0 [&>ul]:mt-1 [&>ul]:mb-2">
                        <ReactMarkdown>{msg.content}</ReactMarkdown>
                    </div>
                </MarkdownErrorBoundary>
            </div>
            {msg.toolCalls && <AgentContributions toolCalls={msg.toolCalls} />}
        </div>
    </div>
);

const Sidebar = ({ onUploadClick, isCollapsed, toggleSidebar }) => {
    const [input, setInput] = useState('');
    const [messages, setMessages] = useState([]);
    const [isLoading, setIsLoading] = useState(false);
    const [activeAgents, setActiveAgents] = useState([]);
    const [modelName, setModelName] = useState('');
    const [sessionId, setSessionId] = useState(null);
    const [isLoadingHistory, setIsLoadingHistory] = useState(true);
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    // Load or create chat session on mount
    useEffect(() => {
        const initSession = async () => {
            try {
                // Check for existing sessions
                const sessionsRes = await fetch('http://localhost:8000/chat/sessions');
                const sessions = await sessionsRes.json();

                if (sessions.length > 0) {
                    // Load the most recent session
                    const latestSession = sessions[0];
                    const sessionRes = await fetch(`http://localhost:8000/chat/sessions/${latestSession.id}`);
                    const sessionData = await sessionRes.json();

                    setSessionId(latestSession.id);
                    if (sessionData.messages && sessionData.messages.length > 0) {
                        setMessages(sessionData.messages.map(m => ({
                            role: m.role,
                            content: m.content,
                            toolCalls: m.tool_calls
                        })));
                    } else {
                        // Empty session, add welcome message
                        setMessages([
                            { role: 'assistant', content: "Hello! I'm the Orchestrator. I coordinate the team to analyze your portfolio. What would you like to know?" }
                        ]);
                    }
                } else {
                    // No sessions exist, will create one on first message
                    setMessages([
                        { role: 'assistant', content: "Hello! I'm the Orchestrator. I coordinate the team to analyze your portfolio. What would you like to know?" }
                    ]);
                }
            } catch (error) {
                console.error('Failed to load chat history:', error);
                setMessages([
                    { role: 'assistant', content: "Hello! I'm the Orchestrator. I coordinate the team to analyze your portfolio. What would you like to know?" }
                ]);
            } finally {
                setIsLoadingHistory(false);
            }
        };
        initSession();
    }, []);

    useEffect(() => {
        const fetchConfig = async () => {
            try {
                const response = await fetch('http://localhost:8000/config');
                const data = await response.json();
                if (data.model_name) {
                    setModelName(data.model_name);
                }
            } catch (error) {
                console.error('Failed to fetch config:', error);
            }
        };
        fetchConfig();
    }, []);

    const handleNewChat = async () => {
        try {
            const response = await fetch('http://localhost:8000/chat/sessions', {
                method: 'POST'
            });
            const data = await response.json();
            setSessionId(data.id);
            setMessages([
                { role: 'assistant', content: "Hello! I'm the Orchestrator. I coordinate the team to analyze your portfolio. What would you like to know?" }
            ]);
        } catch (error) {
            console.error('Failed to create new session:', error);
        }
    };

    const handleSend = async (e) => {
        e.preventDefault();
        if (!input.trim()) return;

        const userMsg = { role: 'user', content: input };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setIsLoading(true);

        // Simulate agent activity
        setActiveAgents(['orchestrator']);

        try {
            const response = await fetch('http://localhost:8000/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: input,
                    session_id: sessionId
                })
            });
            const data = await response.json();

            // Update session ID if this was the first message
            if (data.session_id && !sessionId) {
                setSessionId(data.session_id);
            }

            // Simulate agents becoming active based on tool calls
            if (data.tool_calls && data.tool_calls.length > 0) {
                const agentIds = [...new Set(data.tool_calls.map(tc => TOOL_TO_AGENT[tc.tool] || 'orchestrator'))];
                setActiveAgents(agentIds);

                // Clear active state after a delay
                setTimeout(() => setActiveAgents([]), 2000);
            }

            setMessages(prev => [...prev, {
                role: 'assistant',
                content: data.response,
                toolCalls: data.tool_calls
            }]);
        } catch (error) {
            console.error(error);
            setMessages(prev => [...prev, { role: 'assistant', content: "Sorry, I'm having trouble connecting to the team." }]);
        } finally {
            setIsLoading(false);
            setTimeout(() => setActiveAgents([]), 1500);
        }
    };

    const getAgentStatus = (agentId) => {
        if (isLoading && agentId === 'orchestrator') return 'active';
        if (activeAgents.includes(agentId)) return 'active';
        return 'idle';
    };

    return (
        <aside className={`${isCollapsed ? 'w-16' : 'w-80'} bg-gray-950 h-screen flex flex-col border-r border-gray-800/50 fixed left-0 top-0 hidden lg:flex font-sans shadow-2xl z-50 transition-all duration-300`}>
            {/* Header with Agents */}
            <div className={`p-3 border-b border-gray-800/50 bg-gray-900/30 ${isCollapsed ? 'px-2' : ''}`}>
                <div className={`flex items-center ${isCollapsed ? 'justify-center' : 'justify-between'} mb-2`}>
                    {!isCollapsed && (
                        <div className="flex items-center gap-2">
                            <h2 className="text-[10px] font-semibold text-gray-500 uppercase tracking-widest flex items-center gap-1.5">
                                <Activity className="w-3 h-3 text-blue-500" />
                                Agent Team
                            </h2>
                            <button
                                onClick={handleNewChat}
                                className="p-1 hover:bg-gray-800 rounded text-gray-500 hover:text-emerald-400 transition-colors"
                                title="New Chat"
                            >
                                <MessageSquarePlus className="w-3.5 h-3.5" />
                            </button>
                        </div>
                    )}
                    <button
                        onClick={toggleSidebar}
                        className="p-1 hover:bg-gray-800 rounded text-gray-500 hover:text-gray-300 transition-colors"
                    >
                        {isCollapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
                    </button>
                </div>

                <div className={`${isCollapsed ? 'space-y-1' : 'grid grid-cols-2 gap-1'}`}>
                    {AGENTS.map(agent => (
                        <AgentItem
                            key={agent.id}
                            agent={agent}
                            status={getAgentStatus(agent.id)}
                            collapsed={isCollapsed}
                        />
                    ))}
                </div>
            </div>

            {/* Chat Area */}
            {!isCollapsed && (
                <div className="flex-1 overflow-y-auto p-3 space-y-2 bg-gradient-to-b from-gray-950 to-gray-900/50 custom-scrollbar">
                    {isLoadingHistory ? (
                        <div className="flex items-center justify-center h-full text-gray-500 text-xs">
                            <Loader2 className="w-4 h-4 animate-spin mr-2" />
                            Loading chat history...
                        </div>
                    ) : (
                        <>
                            {messages.map((msg, idx) => (
                                <ChatMessage key={idx} msg={msg} />
                            ))}
                            {isLoading && (
                                <div className="flex items-center gap-2 text-gray-500 text-xs ml-9">
                                    <Loader2 className="w-3 h-3 animate-spin" />
                                    <span className="animate-pulse">Thinking...</span>
                                </div>
                            )}
                            <div ref={messagesEndRef} />
                        </>
                    )}
                </div>
            )}

            {isCollapsed && <div className="flex-1" />}

            {/* Input Area */}
            <div className={`p-3 border-t border-gray-800/50 bg-gray-900/50 ${isCollapsed ? 'flex flex-col items-center gap-2' : ''}`}>
                {isCollapsed ? (
                    <button
                        onClick={onUploadClick}
                        className="p-2 bg-gray-800 hover:bg-gray-700 text-gray-400 hover:text-gray-200 rounded-lg transition-all border border-gray-700/50"
                        title="Upload Portfolio CSV"
                    >
                        <Upload className="w-4 h-4" />
                    </button>
                ) : (
                    <>
                        <form onSubmit={handleSend} className="relative">
                            <button
                                type="button"
                                onClick={onUploadClick}
                                className="absolute left-2 top-1/2 -translate-y-1/2 p-1.5 text-gray-500 hover:text-gray-300 hover:bg-gray-700/50 rounded transition-colors"
                                title="Upload Portfolio"
                            >
                                <Paperclip className="w-4 h-4" />
                            </button>
                            <input
                                type="text"
                                value={input}
                                onChange={(e) => setInput(e.target.value)}
                                placeholder="Ask about your portfolio..."
                                className="w-full bg-gray-800/50 text-gray-200 text-sm rounded-xl pl-10 pr-10 py-2.5 border border-gray-700/50 focus:border-blue-500/50 focus:ring-1 focus:ring-blue-500/30 focus:outline-none transition-all placeholder-gray-600"
                            />
                            <button
                                type="submit"
                                disabled={!input.trim() || isLoading}
                                className="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 bg-blue-600 text-white rounded-lg hover:bg-blue-500 transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
                            >
                                <Send className="w-3.5 h-3.5" />
                            </button>
                        </form>
                        <div className="text-[9px] text-gray-600 text-center mt-1.5 flex items-center justify-center gap-1">
                            <span className="w-1 h-1 rounded-full bg-emerald-500/60"></span>
                            Powered by {modelName || 'Gemini'}
                        </div>
                    </>
                )}
            </div>
        </aside>
    );
};

export default Sidebar;
