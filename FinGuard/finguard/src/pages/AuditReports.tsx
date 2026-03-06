import React, { useState, useEffect } from 'react';

export default function AuditReports() {
  const [reports, setReports] = useState([]);
  const [selectedReport, setSelectedReport] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://localhost:8000/api/audit-reports')
      .then(res => res.json())
      .then(data => {
        setReports(data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  const getRiskColor = (risk: number) => {
    if (risk <= 5) return '#10b981';
    if (risk <= 7) return '#f59e0b';
    return '#ef4444';
  };

  return (
    <div className="page-container">

      <div style={{ display: 'flex', gap: '12px', marginBottom: '16px', alignItems: 'center', flexWrap: 'wrap' }}>
        <select className="filter-select">
          <option>All Companies</option>
          <option>High Risk Only</option>
          <option>Completed Reports</option>
        </select>
        <input type="date" className="date-filter" />
        <button className="export-btn">Export All</button>
      </div>

      {loading ? (
        <div className="empty-state">
          <p>Loading audit reports...</p>
        </div>
      ) : reports.length === 0 ? (
        <div className="empty-state">
          <p>No audit reports available. Upload prospectus documents to generate reports.</p>
        </div>
      ) : (
        <div className="reports-grid">
          {reports.map((report: any, index) => (
            <div 
              key={index} 
              className={`report-card ${selectedReport === index ? 'selected' : ''}`}
              onClick={() => setSelectedReport(index)}
            >
              <div className="report-header">
                <h3>{report.company_name}</h3>
                <span className="status completed">
                  Completed
                </span>
              </div>
              <div className="report-details">
                <div className="detail-item">
                  <span>Date:</span>
                  <span>{new Date(report.created_at).toLocaleDateString()}</span>
                </div>
                <div className="detail-item">
                  <span>Risk Score:</span>
                  <span style={{ color: getRiskColor(report.risk_score), fontWeight: 'bold' }}>
                    {report.risk_score}/10
                  </span>
                </div>
              </div>
              <div className="report-actions">
                <button className="view-btn">View Report</button>
                <button className="download-btn">Download</button>
              </div>
            </div>
          ))}
        </div>
      )}

      {selectedReport && (
        <div className="report-preview">
          <h3>Report Preview</h3>
          <p>Detailed audit report content would appear here...</p>
        </div>
      )}
    </div>
  );
}