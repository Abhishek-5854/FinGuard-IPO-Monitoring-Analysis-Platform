import React, { useState, useEffect } from 'react';
import { AuditPanel } from '../components/AuditPanel';
import { ChatPanel } from '../components/ChatPanel';

export default function IPOAnalysis() {
  const [selectedCompany, setSelectedCompany] = useState('TechVision Ltd.');
  const [ipos, setIpos] = useState([]);
  const [isChatCollapsed, setIsChatCollapsed] = useState(false);

  useEffect(() => {
    // Fetch IPO data
    fetch('http://localhost:8000/api/ipos')
      .then(res => res.json())
      .then(data => {
        setIpos(data);
        if (data.length > 0) {
          setSelectedCompany(data[0].company_name);
        }
      })
      .catch(err => console.error(err));
  }, []);

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>IPO Analysis</h1>
        <p>AI-powered analysis and interactive chat for IPO evaluation</p>
      </div>

      {/* Company Selector */}
      <div className="content-section">
        <h2>Select IPO for Analysis</h2>
        <div className="flex flex-wrap gap-3 mb-6">
          {ipos.map((ipo: any) => (
            <button
              key={ipo.company_name}
              onClick={() => setSelectedCompany(ipo.company_name)}
              className={`px-4 py-2 rounded-lg border transition-colors ${
                selectedCompany === ipo.company_name
                  ? 'bg-[#1e3a5f] text-white border-[#1e3a5f]'
                  : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50'
              }`}
            >
              {ipo.company_name}
            </button>
          ))}
        </div>
      </div>

      {/* Analysis Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 h-[600px]">
        {/* Audit Panel */}
        <div className="h-full">
          <AuditPanel companyName={selectedCompany} />
        </div>

        {/* Chat Panel */}
        <div className="h-full">
          <ChatPanel 
            companyName={selectedCompany}
            isCollapsed={isChatCollapsed}
            onToggleCollapse={() => setIsChatCollapsed(!isChatCollapsed)}
          />
        </div>
      </div>

      {/* Additional Info */}
      <div className="content-section mt-6">
        <h3>How to Use IPO Analysis</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
          <div className="bg-blue-50 p-4 rounded-lg border border-blue-200">
            <h4 className="font-semibold text-blue-900 mb-2">📊 AI Audit Summary</h4>
            <p className="text-sm text-blue-800">
              Get comprehensive risk analysis, pros/cons, and investment recommendations powered by Azure OpenAI.
            </p>
          </div>
          <div className="bg-green-50 p-4 rounded-lg border border-green-200">
            <h4 className="font-semibold text-green-900 mb-2">💬 Interactive Chat</h4>
            <p className="text-sm text-green-800">
              Ask specific questions about the IPO, compare with others, or get detailed explanations using LangChain integration.
            </p>
          </div>
          <div className="bg-purple-50 p-4 rounded-lg border border-purple-200">
            <h4 className="font-semibold text-purple-900 mb-2">📄 RHP Access</h4>
            <p className="text-sm text-purple-800">
              Download and access Red Herring Prospectus documents directly linked to each IPO for detailed analysis.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}