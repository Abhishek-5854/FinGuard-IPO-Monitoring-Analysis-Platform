import React from "react";
import "../styles/layout.css";

interface NavItem {
  id: string;
  label: string;
  icon: string;
}

interface SidebarProps {
  navItems: NavItem[];
  activeNav: string;
  onNavClick: (itemId: string) => void;
}

export default function Sidebar({ navItems, activeNav, onNavClick }: SidebarProps) {
  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <span className="logo-icon">🛡️</span>
        <span>FinGuard</span>
      </div>
      <nav className="sidebar-menu">
        {navItems.map(item => (
          <button
            key={item.id}
            className={`sidebar-menu-item${activeNav === item.id ? " active" : ""}`}
            onClick={() => onNavClick(item.id)}
            aria-label={`Navigate to ${item.label}`}
            title={item.label}
          >
            <span className="menu-icon">{item.icon}</span>
            <span className="menu-label">{item.label}</span>
          </button>
        ))}
      </nav>
      <div className="sidebar-footer">
        <span>© 2025 FinGuard AI</span>
      </div>
    </aside>
  );
}
