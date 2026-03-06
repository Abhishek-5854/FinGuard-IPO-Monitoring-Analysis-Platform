import React, { useState, useEffect } from "react";

export default function IPOTable() {
  const [ipos, setIpos] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://localhost:8000/api/ipos')
      .then(res => res.json())
      .then(data => {
        setIpos(data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <div className="content-section">
        <h2>IPO Listings</h2>
        <div className="empty-state">
          <p>Loading IPO data from SEBI...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="content-section">
      <h2>Live IPO Data from SEBI</h2>
      {ipos.length === 0 ? (
        <div className="empty-state">
          <p>No IPO data available. Backend is fetching latest data from SEBI.</p>
        </div>
      ) : (
        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Company Name</th>
                <th>Issue Size</th>
                <th>Price Band</th>
                <th>Timeline</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {ipos.map((ipo: any, index) => (
                <tr key={index}>
                  <td>{ipo.company_name}</td>
                  <td>{ipo.issue_size}</td>
                  <td>{ipo.price_band}</td>
                  <td>{ipo.timeline}</td>
                  <td>
                    <span className={`status ${ipo.status.toLowerCase()}`}>
                      {ipo.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}