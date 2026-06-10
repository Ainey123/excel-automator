import { useState } from 'react';
import './index.css';
import Dashboard from './components/Dashboard';
import Settings from './components/Settings';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');

  return (
    <div className="app-container">
      <header>
        <h1>Excel Automator</h1>
        <div className="nav-tabs">
          <button 
            className={`nav-btn ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            Dashboard
          </button>
          <button 
            className={`nav-btn ${activeTab === 'settings' ? 'active' : ''}`}
            onClick={() => setActiveTab('settings')}
          >
            Settings
          </button>
        </div>
      </header>

      <main>
        {activeTab === 'dashboard' ? <Dashboard /> : <Settings />}
      </main>
    </div>
  );
}

export default App;
