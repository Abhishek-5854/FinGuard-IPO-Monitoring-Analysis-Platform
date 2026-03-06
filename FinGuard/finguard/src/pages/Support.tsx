import React, { useState } from 'react';

export default function Support() {
  const [selectedCategory, setSelectedCategory] = useState('');
  const [message, setMessage] = useState('');

  const faqs = [
    { q: 'How accurate is the AI analysis?', a: 'Our AI achieves 87% average confidence with continuous learning from market data.' },
    { q: 'What file formats are supported?', a: 'We support PDF, DOC, and DOCX files up to 50MB in size.' },
    { q: 'How long does analysis take?', a: 'Most analyses complete within 2-5 minutes depending on document complexity.' },
    { q: 'Can I export reports?', a: 'Yes, reports can be exported in PDF and Excel formats.' }
  ];

  return (
    <div className="page-container">

      <div className="support-grid">
        <div className="support-section">
          <h3>📞 Contact Support</h3>
          <form className="support-form">
            <select 
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              required
            >
              <option value="">Select Category</option>
              <option value="technical">Technical Issue</option>
              <option value="billing">Billing Question</option>
              <option value="feature">Feature Request</option>
              <option value="other">Other</option>
            </select>
            
            <input 
              type="email" 
              placeholder="Your email address" 
              required 
            />
            
            <textarea 
              placeholder="Describe your issue or question..."
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              rows={5}
              required
            />
            
            <button type="submit" className="submit-btn">Send Message</button>
          </form>
        </div>

        <div className="support-section">
          <h3>❓ Frequently Asked Questions</h3>
          <div className="faq-list">
            {faqs.map((faq, index) => (
              <details key={index} className="faq-item">
                <summary>{faq.q}</summary>
                <p>{faq.a}</p>
              </details>
            ))}
          </div>
        </div>
      </div>

      <div className="support-resources">
        <h3>📚 Resources</h3>
        <div className="resource-grid">
          <div className="resource-card">
            <div className="resource-icon">📖</div>
            <h4>User Guide</h4>
            <p>Complete guide to using FinGuard</p>
            <button>View Guide</button>
          </div>
          <div className="resource-card">
            <div className="resource-icon">🎥</div>
            <h4>Video Tutorials</h4>
            <p>Step-by-step video instructions</p>
            <button>Watch Videos</button>
          </div>
          <div className="resource-card">
            <div className="resource-icon">🔧</div>
            <h4>API Documentation</h4>
            <p>Technical documentation for developers</p>
            <button>View Docs</button>
          </div>
        </div>
      </div>
    </div>
  );
}