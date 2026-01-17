import React, { useState } from 'react';
import ReasoningDrawer from './ReasoningDrawer';
import ProposalNotification from './ProposalNotification';

const Dashboard = () => {
    const [isDrawerOpen, setIsDrawerOpen] = useState(false);

    return (
        <div className="flex flex-col gap-8">
            <div className="flex items-center justify-between">
                <div>
                    <h2 className="text-2xl font-bold text-gray-900">Proposal Stage</h2>
                    <span className="px-3 py-1 bg-green-100 text-green-700 text-xs font-bold rounded-full uppercase tracking-wider">
                        Consensus Reached
                    </span>
                </div>

                <ProposalNotification
                    onOpenDrawer={() => setIsDrawerOpen(true)}
                />
            </div>

            <div className="bg-gray-50 rounded-xl border border-dashed border-gray-300 p-8 text-center">
                <p className="text-gray-500">
                    Check the notification bell above ↗
                </p>
            </div>

            <ReasoningDrawer
                isOpen={isDrawerOpen}
                onClose={() => setIsDrawerOpen(false)}
            />
        </div>
    );
};

export default Dashboard;
