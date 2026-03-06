import React, { useState, useEffect } from 'react';

export default function Settings() {
  const [notifications, setNotifications] = useState(true);
  const [darkMode, setDarkMode] = useState(false);
  const [autoAnalysis, setAutoAnalysis] = useState(true);
  const [schedulerStatus, setSchedulerStatus] = useState('unknown');
  const [lastScraping, setLastScraping] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    fetchSchedulerStatus();
  }, []);

  const fetchSchedulerStatus = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/scheduler/status');
      const data = await response.json();
      setSchedulerStatus(data.status);
    } catch (error) {
      console.error('Failed to fetch scheduler status:', error);
    }
  };

  const handleManualScraping = async () => {
    setIsLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/manual-scraping', {
        method: 'POST'
      });
      const data = await response.json();
      setLastScraping(new Date().toLocaleString());
      alert(`Scraping completed! Processed: ${data.processed_ipos} IPOs, New: ${data.new_ipos}`);
    } catch (error) {
      alert('Scraping failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const toggleScheduler = async (action: 'start' | 'stop') => {
    try {
      const response = await fetch(`http://localhost:8000/api/scheduler/${action}`, {
        method: 'POST'
      });
      const data = await response.json();
      setSchedulerStatus(data.status);
      alert(data.message);
    } catch (error) {
      alert(`Failed to ${action} scheduler`);
    }
  };

  return (
    <div className="page-container">

      <div className="settings-grid">
        <div className="settings-section">
          <h3>🔄 Data Scraping</h3>
          <div className="setting-item">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
              <span style={{ fontWeight: '500' }}>Scheduler Status:</span>
              <span style={{
                padding: '4px 12px',
                borderRadius: '6px',
                fontSize: '12px',
                fontWeight: '600',
                background: schedulerStatus === 'running' ? '#dcfce7' : '#fef3c7',
                color: schedulerStatus === 'running' ? '#166534' : '#92400e'
              }}>
                {schedulerStatus === 'running' ? '🟢 Running' : schedulerStatus === 'stopped' ? '🔴 Stopped' : '⚪ Unknown'}
              </span>
            </div>
          </div>
          <div className="setting-item">
            <label>
              Last Manual Scraping: {lastScraping || 'Never'}
            </label>
          </div>
          <div className="setting-item">
            <button 
              onClick={handleManualScraping}
              disabled={isLoading}
              className="settings-btn"
            >
              {isLoading ? 'Scraping...' : 'Run Manual Scraping'}
            </button>
          </div>
          <div className="setting-item">
            <div style={{display: 'flex', gap: '8px'}}>
              <button 
                onClick={() => toggleScheduler('start')}
                className="settings-btn"
                disabled={schedulerStatus === 'running'}
              >
                Start Scheduler
              </button>
              <button 
                onClick={() => toggleScheduler('stop')}
                className="settings-btn danger"
                disabled={schedulerStatus === 'stopped'}
              >
                Stop Scheduler
              </button>
            </div>
          </div>
        </div>

        <div className="settings-section">
          <h3>🔔 Notifications</h3>
          <div className="setting-item">
            <label>
              <input 
                type="checkbox" 
                checked={notifications}
                onChange={(e) => setNotifications(e.target.checked)}
              />
              Email notifications for new IPO alerts
            </label>
          </div>
          <div className="setting-item">
            <label>
              <input type="checkbox" defaultChecked />
              Push notifications for audit completions
            </label>
          </div>
          <div className="setting-item">
            <label>
              <input type="checkbox" />
              SMS alerts for high-risk IPOs
            </label>
          </div>
          <div className="setting-item">
            <label>
              Notification frequency:
              <select>
                <option>Immediate</option>
                <option selected>Daily digest</option>
                <option>Weekly summary</option>
              </select>
            </label>
          </div>
        </div>

        <div className="settings-section">
          <h3>🎨 Appearance</h3>
          <div className="setting-item">
            <label>
              <input 
                type="checkbox" 
                checked={darkMode}
                onChange={(e) => setDarkMode(e.target.checked)}
              />
              Dark mode
            </label>
          </div>
          <div className="setting-item">
            <label>
              Font size:
              <select>
                <option>Small</option>
                <option selected>Medium</option>
                <option>Large</option>
              </select>
            </label>
          </div>
          <div className="setting-item">
            <label>
              Theme color:
              <select>
                <option selected>Blue</option>
                <option>Green</option>
                <option>Purple</option>
              </select>
            </label>
          </div>
          <div className="setting-item">
            <label>
              <input type="checkbox" defaultChecked />
              Compact layout
            </label>
          </div>
        </div>

        <div className="settings-section">
          <h3>🤖 AI Analysis</h3>
          <div className="setting-item">
            <label>
              <input 
                type="checkbox" 
                checked={autoAnalysis}
                onChange={(e) => setAutoAnalysis(e.target.checked)}
              />
              Automatic analysis on file upload
            </label>
          </div>
          <div className="setting-item">
            <label>
              Analysis depth:
              <select>
                <option>Basic</option>
                <option selected>Standard</option>
                <option>Comprehensive</option>
              </select>
            </label>
          </div>
          <div className="setting-item">
            <label>
              <input type="checkbox" defaultChecked />
              Real-time risk monitoring
            </label>
          </div>
          <div className="setting-item">
            <label>
              Confidence threshold:
              <select>
                <option>70%</option>
                <option selected>80%</option>
                <option>90%</option>
              </select>
            </label>
          </div>
        </div>

        <div className="settings-section">
          <h3>📊 Data & Privacy</h3>
          <div className="setting-item">
            <label>
              <input type="checkbox" defaultChecked />
              Allow data collection for improvements
            </label>
          </div>
          <div className="setting-item">
            <label>
              Data retention period:
              <select>
                <option>30 days</option>
                <option selected>90 days</option>
                <option>1 year</option>
              </select>
            </label>
          </div>
          <div className="setting-item">
            <button className="settings-btn">Export Data</button>
          </div>
          <div className="setting-item">
            <button className="settings-btn danger">Clear All Data</button>
          </div>
        </div>
      </div>

      <div className="settings-footer">
        <button className="save-btn">Save Changes</button>
        <button className="reset-btn">Reset to Defaults</button>
      </div>
    </div>
  );
}