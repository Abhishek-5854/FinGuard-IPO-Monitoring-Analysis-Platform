import React from "react";
import "../styles/modal.css";

interface LoginModalProps {
  onClose: () => void;
  onLogin: () => void;
  onSignup: () => void;
}

export default function LoginModal({ onClose, onLogin, onSignup }: LoginModalProps) {
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onLogin();
  };

  return (
    <div className="modal-overlay" role="dialog" aria-modal="true">
      <div className="modal-window">
        <h2>Login to FinGuard</h2>
        <form onSubmit={handleSubmit}>
          <label>
            Email Address
            <input type="email" required placeholder="Enter your email" />
          </label>
          <label>
            Password
            <input type="password" required placeholder="Enter your password" />
          </label>
          <button type="submit" className="modal-btn">Login</button>
        </form>
        <div className="modal-footer">
          <button onClick={onSignup} className="modal-link">Create Account</button>
          <button onClick={onClose} className="modal-link">Cancel</button>
        </div>
      </div>
    </div>
  );
}