import React, { useState } from 'react';
import Layout from './components/Layout';
import Dashboard from './components/Dashboard';
import UploadPortfolio from './components/UploadPortfolio';
import AnalysisResult from './components/AnalysisResult';
import HoldingsTable from './components/HoldingsTable';
import AnalyticsPanel from './components/AnalyticsPanel';
import ExposurePanel from './components/ExposurePanel';
import { X } from 'lucide-react';

function App() {
  const [selectedAccount, setSelectedAccount] = useState('All');
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
  const [forceRefresh, setForceRefresh] = useState(0);

  const handleUploadSuccess = () => {
    setIsUploadModalOpen(false);
    setForceRefresh(prev => prev + 1);
  };

  return (
    <Layout
      onUploadClick={() => setIsUploadModalOpen(true)}
      selectedAccount={selectedAccount}
      onSelectAccount={setSelectedAccount}
      refreshTrigger={forceRefresh}
    >
      <div className="space-y-8">
        <AnalyticsPanel portfolioId={1} selectedAccount={selectedAccount} />
        <ExposurePanel portfolioId={1} selectedAccount={selectedAccount} />
        <HoldingsTable selectedAccount={selectedAccount} refreshTrigger={forceRefresh} />
        <div className="mt-8">
          {/* Passing a static ID for now as we transition to account-based views */}
          <AnalysisResult portfolioId={1} selectedAccount={selectedAccount} />
        </div>
      </div>

      {/* Upload Modal */}
      {isUploadModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-md overflow-hidden relative animate-in fade-in zoom-in duration-200">
            <div className="p-4 border-b border-gray-100 flex justify-between items-center bg-gray-50">
              <h3 className="font-bold text-gray-900">Upload Portfolio</h3>
              <button
                onClick={() => setIsUploadModalOpen(false)}
                className="p-1 hover:bg-gray-200 rounded-full transition-colors text-gray-500"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="p-4">
              <UploadPortfolio onUploadSuccess={handleUploadSuccess} />
            </div>
          </div>
        </div>
      )}
    </Layout>
  );
}

export default App;
