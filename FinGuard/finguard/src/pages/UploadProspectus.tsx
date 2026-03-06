import React, { useState } from 'react';
import { ChatPanel } from '../components/ChatPanel';

export default function UploadProspectus() {
  const [dragActive, setDragActive] = useState(false);
  const [uploadedFiles, setUploadedFiles] = useState<string[]>([]);
  const [selectedCompany, setSelectedCompany] = useState('');
  const [showChat, setShowChat] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const fileName = e.dataTransfer.files[0].name;
      const companyName = fileName.replace(/\.(pdf|doc|docx)$/i, '').replace(/[-_]/g, ' ');
      setUploadedFiles(prev => [...prev, fileName]);
      setSelectedCompany(companyName);
      setIsProcessing(true);
      setTimeout(() => {
        setIsProcessing(false);
        setShowChat(true);
      }, 2000);
    }
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const fileName = e.target.files[0].name;
      const companyName = fileName.replace(/\.(pdf|doc|docx)$/i, '').replace(/[-_]/g, ' ');
      setUploadedFiles(prev => [...prev, fileName]);
      setSelectedCompany(companyName);
      setIsProcessing(true);
      setTimeout(() => {
        setIsProcessing(false);
        setShowChat(true);
      }, 2000);
    }
  };

  return (
    <div className="page-container">

      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '16px', marginBottom: '16px' }}>
        <div 
          className={`upload-area ${dragActive ? 'drag-active' : ''}`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
        >
          <div className="upload-icon">📄</div>
          <h3>Drag & Drop Files Here</h3>
          <p>or click to browse files</p>
          <input 
            type="file" 
            accept=".pdf,.doc,.docx" 
            onChange={handleFileInput}
            className="file-input"
          />
          <button className="upload-btn">Choose Files</button>
        </div>

        <div className="upload-info">
          <h4>Supported Formats</h4>
          <ul>
            <li>PDF documents (.pdf)</li>
            <li>Word documents (.doc, .docx)</li>
            <li>Maximum file size: 50MB</li>
          </ul>
        </div>
      </div>

      {uploadedFiles.length > 0 && (
        <div className="uploaded-files">
          <h3 style={{ fontSize: '1.25rem', fontWeight: '600', marginBottom: '1rem', color: '#1e293b' }}>Uploaded Files</h3>
          {uploadedFiles.map((file, index) => (
            <div key={index} className="file-item" style={{
              display: 'flex',
              alignItems: 'center',
              gap: '12px',
              padding: '16px',
              background: 'white',
              borderRadius: '12px',
              border: '1px solid #e2e8f0',
              marginBottom: '12px',
              boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
            }}>
              <span className="file-icon" style={{ fontSize: '24px' }}>📄</span>
              <span className="file-name" style={{ flex: 1, fontWeight: '500', color: '#334155' }}>{file}</span>
              {isProcessing ? (
                <span className="file-status" style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  color: '#3b82f6',
                  fontSize: '14px',
                  fontWeight: '500'
                }}>
                  <span className="animate-spin" style={{ display: 'inline-block' }}>⏳</span>
                  Processing...
                </span>
              ) : (
                <span className="file-status" style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  color: '#10b981',
                  fontSize: '14px',
                  fontWeight: '500'
                }}>
                  ✅ Ready
                </span>
              )}
            </div>
          ))}
        </div>
      )}

      {isProcessing && (
        <div style={{
          marginTop: '2rem',
          padding: '2rem',
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          borderRadius: '16px',
          color: 'white',
          textAlign: 'center',
          boxShadow: '0 10px 25px rgba(102, 126, 234, 0.3)'
        }}>
          <div style={{ fontSize: '48px', marginBottom: '1rem' }}>🤖</div>
          <h3 style={{ fontSize: '1.5rem', fontWeight: '600', marginBottom: '0.5rem' }}>Analyzing Prospectus...</h3>
          <p style={{ opacity: 0.9, fontSize: '14px' }}>Extracting insights from {selectedCompany} IPO document</p>
          <div style={{
            marginTop: '1.5rem',
            display: 'flex',
            justifyContent: 'center',
            gap: '8px'
          }}>
            <div className="animate-bounce" style={{ width: '8px', height: '8px', background: 'white', borderRadius: '50%', animationDelay: '0s' }}></div>
            <div className="animate-bounce" style={{ width: '8px', height: '8px', background: 'white', borderRadius: '50%', animationDelay: '0.2s' }}></div>
            <div className="animate-bounce" style={{ width: '8px', height: '8px', background: 'white', borderRadius: '50%', animationDelay: '0.4s' }}></div>
          </div>
        </div>
      )}

      {showChat && selectedCompany && !isProcessing && (
        <div className="content-section" style={{
          marginTop: '2rem',
          background: 'white',
          borderRadius: '16px',
          padding: '1.5rem',
          boxShadow: '0 4px 6px rgba(0,0,0,0.05), 0 10px 15px rgba(0,0,0,0.1)',
          border: '1px solid #e2e8f0'
        }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            marginBottom: '1rem',
            paddingBottom: '1rem',
            borderBottom: '2px solid #f1f5f9'
          }}>
            <span style={{ fontSize: '32px' }}>💬</span>
            <div>
              <h3 style={{ fontSize: '1.25rem', fontWeight: '600', color: '#1e293b', margin: 0 }}>AI Analysis Chat</h3>
              <p style={{ fontSize: '14px', color: '#64748b', margin: 0 }}>{selectedCompany}</p>
            </div>
          </div>
          <div className="h-[500px]">
            <ChatPanel 
              companyName={selectedCompany}
              isCollapsed={false}
              onToggleCollapse={() => setShowChat(!showChat)}
            />
          </div>
        </div>
      )}
    </div>
  );
}