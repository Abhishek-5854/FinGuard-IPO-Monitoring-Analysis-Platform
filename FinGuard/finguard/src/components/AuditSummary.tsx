// import React from "react";
import "../styles/audit.css";

export default function AuditSummary() {
    return (
        <section className="audit-summary" aria-labelledby="audit-summary-header">
            <div className="audit-summary-header" id="audit-summary-header">
                <span aria-label="info" style={{ marginRight: "8px" }}>ℹ️</span>
                AI Audit Summary
            </div>
            <div className="audit-summary-content">
                <strong>TechVision Ltd.</strong>
                <br />
                Risk Score: [Pending AI Analysis]
            </div>
        </section>
    );
}