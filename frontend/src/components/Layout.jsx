import React from 'react';
import { Clock } from 'lucide-react';
import Sidebar from './Sidebar';
import Header from './Header';

const Layout = ({ children, onUploadClick, selectedAccount, onSelectAccount, refreshTrigger }) => {
    const [isCollapsed, setIsCollapsed] = React.useState(false);

    return (
        <div className="min-h-screen bg-gray-50 text-gray-900 font-sans">
            <Sidebar
                onUploadClick={onUploadClick}
                isCollapsed={isCollapsed}
                toggleSidebar={() => setIsCollapsed(!isCollapsed)}
            />
            <div className={`min-h-screen flex flex-col transition-all duration-300 ${isCollapsed ? 'lg:pl-20' : 'lg:pl-96'}`}>
                <Header
                    selectedAccount={selectedAccount}
                    onSelectAccount={onSelectAccount}
                    refreshTrigger={refreshTrigger}
                />
                <main className="flex-1 p-6 lg:p-10 relative">
                    {children}
                </main>
                <footer className="border-t border-gray-200 bg-white/50 px-6 py-3 flex items-center justify-end">
                    <div className="flex items-center gap-2 text-gray-400 text-xs">
                        <Clock className="w-3 h-3" />
                        <span>Last updated: {new Date().toLocaleDateString()}</span>
                    </div>
                </footer>
            </div>
        </div>
    );
};

export default Layout;
