import React from "react";
import "../styles/modal.css";

interface SignupModalProps {
  onClose: () => void;
  onLogin: () => void;
}

export default function SignupModal({ onClose, onLogin }: SignupModalProps) {
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onLogin();
  };

  return (
    <div className="modal-overlay" role="dialog" aria-modal="true">
      <div className="modal-window">
        <h2>Create Account</h2>
        <form onSubmit={handleSubmit}>
          <label>
            Full Name
            <input type="text" required placeholder="Enter your full name" />
          </label>
          <label>
            Email Address
            <input type="email" required placeholder="Enter your email" />
          </label>
          <label>
            Password
            <input type="password" required placeholder="Create a password" />
          </label>
          <label>
            Confirm Password
            <input type="password" required placeholder="Confirm your password" />
          </label>
          <button type="submit" className="modal-btn">Create Account</button>
        </form>
        <div className="modal-footer">
          <button onClick={onClose} className="modal-link">Cancel</button>
        </div>
      </div>
    </div>
  );
}