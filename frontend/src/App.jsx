import React, { useState } from 'react';
import Dashboard from './components/Dashboard';
import SimulationForm from './components/SimulationForm';
import Header from './components/Header';
import './App.css';

function App() {
  const [currentView, setCurrentView] = useState('dashboard');
  const [simulations, setSimulations] = useState([]);
  const [selectedSimulation, setSelectedSimulation] = useState(null);

  const handleNewSimulation = (simulationData) => {
    setSimulations([...simulations, simulationData]);
    setSelectedSimulation(simulationData);
    setCurrentView('dashboard');
  };

  return (
    <div className="app">
      <Header 
        currentView={currentView}
        onNavigate={setCurrentView}
      />
      
      <main className="main-content">
        {currentView === 'dashboard' && (
          <Dashboard 
            simulation={selectedSimulation}
            simulations={simulations}
            onSelectSimulation={setSelectedSimulation}
          />
        )}
        
        {currentView === 'new-simulation' && (
          <SimulationForm 
            onSubmit={handleNewSimulation}
            onCancel={() => setCurrentView('dashboard')}
          />
        )}
      </main>
    </div>
  );
}

export default App;
