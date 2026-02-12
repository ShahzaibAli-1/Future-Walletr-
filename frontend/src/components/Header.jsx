import React from 'react';
import { TrendingUp, Plus, Home } from 'lucide-react';

function Header({ currentView, onNavigate }) {
  return (
    <header className="header">
      <div className="header-title">
        <TrendingUp size={32} color="#8BAE66" />
        <h1>Future Wallet</h1>
      </div>
      
      <nav className="header-nav">
        <button 
          className={`nav-button ${currentView === 'dashboard' ? 'active' : ''}`}
          onClick={() => onNavigate('dashboard')}
        >
          <Home size={18} />
          Dashboard
        </button>
        
        <button 
          className={`nav-button ${currentView === 'new-simulation' ? 'active' : ''}`}
          onClick={() => onNavigate('new-simulation')}
        >
          <Plus size={18} />
          New Simulation
        </button>
      </nav>
    </header>
  );
}

export default Header;
