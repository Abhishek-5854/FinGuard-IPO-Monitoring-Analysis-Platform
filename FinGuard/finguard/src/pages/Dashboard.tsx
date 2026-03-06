import React, { useState, useEffect } from 'react';
import ChatbotModal from '../components/ChatbotModal';
import GMPChart from '../components/GMPChart';
import Tooltip from '../components/Tooltip';

export default function Dashboard() {
  const [stats, setStats] = useState({
    live: 0,
    upcoming: 0,
    planned: 0,
    totalValue: "₹0 Cr"
  });
  const [ipos, setIpos] = useState([]);
  const [selectedIPO, setSelectedIPO] = useState<any>(null);
  const [showRHPChat, setShowRHPChat] = useState(false);
  const [loading, setLoading] = useState(true);

  const handleRHPClick = (ipo: any) => {
    setSelectedIPO(ipo);
    setShowRHPChat(true);
  };

  useEffect(() => {
    setLoading(true);
    fetch('http://localhost:8000/api/ipos')
      .then(res => res.json())
      .then(data => {
        setIpos(data);
        setLoading(false);
        // Calculate stats from IPO data
        const live = data.filter((ipo: any) => ipo.status.toLowerCase() === 'live').length;
        const upcoming = data.filter((ipo: any) => ipo.status.toLowerCase() === 'upcoming').length;
        const planned = data.filter((ipo: any) => ipo.status.toLowerCase() === 'planned').length;
        
        // Calculate total value of LIVE IPOs only
        const totalValue = data
          .filter((ipo: any) => ipo.status.toLowerCase() === 'live')
          .reduce((sum: number, ipo: any) => {
            if (!ipo.issue_size) return sum;
            const match = ipo.issue_size.match(/([\d,]+(?:\.\d+)?)/g);
            if (match) {
              const value = parseFloat(match[0].replace(/,/g, ''));
              return sum + (isNaN(value) ? 0 : value);
            }
            return sum;
          }, 0);
        
        setStats({
          live,
          upcoming,
          planned,
          totalValue: `₹${totalValue.toFixed(0)} Cr`
        });
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  return (
    <div className="page-container">

      <div className="dashboard-stats">
        <div className="stat-card">
          <div className="stat-icon">🔴</div>
          <div className="stat-content">
            <h3>{stats.live}</h3>
            <p>Live IPOs</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon">🟡</div>
          <div className="stat-content">
            <h3>{stats.upcoming}</h3>
            <p>Upcoming IPOs</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon">🔵</div>
          <div className="stat-content">
            <h3>{stats.planned}</h3>
            <p>Planned IPOs</p>
          </div>
        </div>
        <div className="stat-card" title="Total issue size of all Live IPOs">
          <div className="stat-icon">💰</div>
          <div className="stat-content">
            <h3>{stats.totalValue}</h3>
            <p>Live IPO Value</p>
          </div>
        </div>
      </div>

      <div className="content-section" style={{ marginTop: '24px' }}>
        <h2>Recent IPO Activity</h2>
        {loading ? (
          <div style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '60px 20px',
            gap: '16px'
          }}>
            <div className="animate-spin" style={{
              width: '48px',
              height: '48px',
              border: '4px solid #e5e7eb',
              borderTopColor: '#3b82f6',
              borderRadius: '50%'
            }}></div>
            <p style={{ color: '#6b7280', fontSize: '15px' }}>Loading IPO data...</p>
          </div>
        ) : ipos.length === 0 ? (
          <div className="empty-state">
            <p>No IPO data available. Backend will fetch data from SEBI automatically.</p>
            <p style={{ fontSize: '0.85rem', marginTop: '8px' }}>Start the backend server to begin data collection.</p>
          </div>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '16px' }}>
            {ipos.map((ipo: any, index) => (
              <div key={index} style={{
                background: 'white',
                padding: '16px',
                borderRadius: '12px',
                boxShadow: '0 2px 8px rgba(0,0,0,0.08)',
                border: '1px solid #e5e7eb',
                display: 'flex',
                flexDirection: 'column',
                gap: '10px'
              }}>
                <h3 style={{ fontSize: '16px', fontWeight: '600', margin: 0, color: '#1f2937' }}>{ipo.company_name}</h3>
                <div style={{ fontSize: '13px', color: '#4b5563', display: 'flex', flexDirection: 'column', gap: '6px' }}>
                  <div>
                    <Tooltip text="Total amount company aims to raise">
                      <strong style={{ borderBottom: '1px dotted #9ca3af' }}>Issue Size:</strong>
                    </Tooltip> {ipo.issue_size}
                  </div>
                  <div>
                    <Tooltip text="Price range per share for the IPO">
                      <strong style={{ borderBottom: '1px dotted #9ca3af' }}>Price Band:</strong>
                    </Tooltip> {ipo.price_band}
                  </div>
                  <div><strong>Timeline:</strong> {ipo.timeline || 'N/A'}</div>
                  {ipo.gmp && (
                    <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <Tooltip text="Grey Market Premium - Unofficial premium over issue price">
                        <strong style={{ borderBottom: '1px dotted #9ca3af' }}>GMP:</strong>
                      </Tooltip>
                      <span style={{ color: '#10b981', fontWeight: '600' }}>{ipo.gmp}</span>
                    </div>
                  )}
                </div>
                <span style={{
                  display: 'inline-block',
                  padding: '4px 10px',
                  borderRadius: '6px',
                  fontSize: '12px',
                  fontWeight: '600',
                  alignSelf: 'flex-start',
                  background: ipo.status.toLowerCase() === 'live' ? '#fee2e2' : ipo.status.toLowerCase() === 'upcoming' ? '#fef3c7' : '#e5e7eb',
                  color: ipo.status.toLowerCase() === 'live' ? '#dc2626' : ipo.status.toLowerCase() === 'upcoming' ? '#d97706' : '#6b7280'
                }}>{ipo.status}</span>
                
                {/* GMP Trend */}
                <div style={{ marginTop: '8px', padding: '10px', background: '#f9fafb', borderRadius: '8px' }}>
                  <div style={{ fontSize: '11px', fontWeight: '600', color: '#6b7280', marginBottom: '6px' }}>GMP Trend</div>
                  {ipo.gmp_history && ipo.gmp_history.length > 0 ? (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                      <div style={{ display: 'flex', alignItems: 'flex-end', gap: '3px', height: '35px' }}>
                        {ipo.gmp_history.slice(0, 7).reverse().map((item: any, i: number) => {
                          const gmpValue = parseInt(item.gmp.replace(/[^\d]/g, '')) || 0;
                          const maxGmp = Math.max(...ipo.gmp_history.slice(0, 7).map((h: any) => parseInt(h.gmp.replace(/[^\d]/g, '')) || 1));
                          return (
                            <div key={i} style={{
                              flex: 1,
                              height: `${maxGmp > 0 && gmpValue > 0 ? (gmpValue / maxGmp) * 100 : 10}%`,
                              background: gmpValue > 0 ? 'linear-gradient(180deg, #10b981 0%, #059669 100%)' : '#e5e7eb',
                              borderRadius: '2px',
                              minHeight: '8px'
                            }} title={`${item.date}: ${item.gmp}`} />
                          );
                        })}
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '9px', color: '#9ca3af' }}>
                        <span>{ipo.gmp_history[Math.min(6, ipo.gmp_history.length - 1)]?.date || ''}</span>
                        <span>{ipo.gmp_history[0]?.date || ''}</span>
                      </div>
                    </div>
                  ) : (
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '50px', color: '#9ca3af', fontSize: '12px' }}>
                      No data found
                    </div>
                  )}
                </div>
                <button
                  onClick={() => handleRHPClick(ipo)}
                  style={{
                    background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
                    color: 'white',
                    border: 'none',
                    padding: '10px',
                    borderRadius: '8px',
                    fontSize: '13px',
                    fontWeight: '600',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px',
                    transition: 'all 0.2s',
                    marginTop: '8px'
                  }}
                  onMouseEnter={(e) => e.currentTarget.style.opacity = '0.9'}
                  onMouseLeave={(e) => e.currentTarget.style.opacity = '1'}
                  title="Analyze RHP with AI"
                >
                  <span>🤖</span>
                  <span>AI Analyze</span>
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
      
      {showRHPChat && selectedIPO && (
        <ChatbotModal
          onClose={() => setShowRHPChat(false)}
          companyName={selectedIPO.company_name}
        />
      )}

      <div style={{
        marginTop: '3rem',
        padding: '16px',
        background: '#fef3c7',
        border: '1px solid #fbbf24',
        borderRadius: '12px',
        fontSize: '13px',
        color: '#92400e',
        textAlign: 'center'
      }}>
        <strong>⚠️ Disclaimer:</strong> FinGuard provides informational analysis only. This is not investment advice. 
        IPO investments carry risks. Consult a SEBI-registered financial advisor before making investment decisions.
      </div>
    </div>
  );
}