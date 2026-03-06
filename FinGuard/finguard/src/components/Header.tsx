import React from "react";
import "../styles/layout.css";

interface HeaderProps {
  activeNav: string;
}

const getPageTitle = (activeNav: string) => {
  const titles = {
    dashboard: "Dashboard",
    upload: "Upload Prospectus", 
    reports: "Audit Reports",
    settings: "Settings",
    support: "Support"
  };
  return titles[activeNav as keyof typeof titles] || "Dashboard";
};

export default function Header({ activeNav }: HeaderProps) {
  return (
    <header className="header">
      <div className="header-content">
        <h1 className="header-title">{getPageTitle(activeNav)}</h1>
      </div>
    </header>
  );
}
