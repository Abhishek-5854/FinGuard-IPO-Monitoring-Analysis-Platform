import React, { useState } from 'react';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import Dashboard from './pages/Dashboard';
import UploadProspectus from './pages/UploadProspectus';
import AuditReports from './pages/AuditReports';
import Settings from './pages/Settings';
import Support from './pages/Support';
import ChatbotModal from './components/ChatbotModal';
import './App.css';

const navItems = [
  { id: "dashboard", label: "Dashboard", icon: "📊" },
  { id: "upload", label: "Upload Prospectus", icon: "📤" },
  { id: "reports", label: "Audit Reports", icon: "📋" },
  { id: "settings", label: "Settings", icon: "⚙️" },
  { id: "support", label: "Support", icon: "💬" }
];

export default function App() {
  const [showChatbot, setShowChatbot] = useState(false);
  const [activeNav, setActiveNav] = useState("dashboard");

  const handleNavClick = (itemId: string) => {
    setActiveNav(itemId);
  };

  const renderPage = () => {
    switch (activeNav) {
      case "dashboard": return <Dashboard />;
      case "upload": return <UploadProspectus />;
      case "reports": return <AuditReports />;
      case "settings": return <Settings />;
      case "support": return <Support />;
      default: return <Dashboard />;
    }
  };

  return (
    <div className="app-layout">
      <Sidebar
        navItems={navItems}
        activeNav={activeNav}
        onNavClick={handleNavClick}
      />
      <main className="main-content">
        <Header activeNav={activeNav} />
        {renderPage()}
      </main>
      
      {showChatbot && (
        <ChatbotModal 
          onClose={() => setShowChatbot(false)} 
          companyName="General IPO Analysis"
        />
      )}
      
      {activeNav !== 'upload' && (
        <button
          className="chatbot-btn"
          onClick={() => setShowChatbot(true)}
          title="AI Assistant"
        >
          🤖
        </button>
      )}
    </div>
  );
}