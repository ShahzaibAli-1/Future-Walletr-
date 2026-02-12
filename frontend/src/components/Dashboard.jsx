import React from 'react';
import { 
  DollarSign, 
  TrendingUp, 
  AlertCircle, 
  Heart,
  PieChart,
  Activity
} from 'lucide-react';
import NetWorthChart from './NetWorthChart';
import VibeIndicator from './VibeIndicator';

function Dashboard({ simulation, simulations, onSelectSimulation }) {
  if (!simulation) {
    return (
      <div className="dashboard-empty">
        <TrendingUp size={64} color="#8BAE66" />
        <h2>No Simulation Selected</h2>
        <p>Create a new simulation or select one from your history to view the dashboard.</p>
      </div>
    );
  }

  const report = simulation.report || {};
  const trajectory = simulation.trajectory || [];
  
  // Safety check
  if (!trajectory.length) {
    return (
      <div className="dashboard-empty">
        <AlertCircle size={64} color="#d9534f" />
        <h2>Invalid Simulation Data</h2>
        <p>The simulation data is incomplete. Please try creating a new simulation.</p>
      </div>
    );
  }
  
  // Get final values
  const finalState = trajectory[trajectory.length - 1];
  const initialState = trajectory[0];
  
  // Calculate metrics with safety checks
  const netWorthChange = finalState.net_worth - initialState.net_worth;
  const netWorthChangePercent = initialState.net_worth !== 0 
    ? (netWorthChange / Math.abs(initialState.net_worth)) * 100 
    : 0;
  
  return (
    <div className="dashboard">
      {/* Simulation Selection */}
      {simulations.length > 1 && (
        <div className="simulation-list">
          <h3 className="simulation-list-title">Your Simulations</h3>
          {simulations.map((sim, index) => (
            <div 
              key={sim.simulation_id}
              className={`simulation-item ${sim.simulation_id === simulation.simulation_id ? 'selected' : ''}`}
              onClick={() => onSelectSimulation(sim)}
            >
              Simulation {index + 1} - {new Date(sim.created_at).toLocaleDateString()}
            </div>
          ))}
        </div>
      )}
      
      {/* Key Metrics */}
      <div className="metrics-grid">
        <div className="metric-card">
          <div className="metric-header">
            <DollarSign size={24} />
            <span>Final Net Worth</span>
          </div>
          <div className="metric-value">
            ${finalState.net_worth.toLocaleString(undefined, { maximumFractionDigits: 2 })}
          </div>
          <div className="metric-label">
            {netWorthChange >= 0 ? '+' : ''}
            ${netWorthChange.toLocaleString(undefined, { maximumFractionDigits: 2 })} 
            ({netWorthChangePercent >= 0 ? '+' : ''}{netWorthChangePercent.toFixed(2)}%)
          </div>
        </div>
        
        <div className="metric-card">
          <div className="metric-header">
            <Activity size={24} />
            <span>Credit Score</span>
          </div>
          <div className="metric-value">
            {finalState.credit_score.toFixed(0)}
          </div>
          <div className="metric-label">
            {finalState.credit_score >= 700 ? (
              <span className="status-badge healthy">Excellent</span>
            ) : finalState.credit_score >= 600 ? (
              <span className="status-badge warning">Good</span>
            ) : (
              <span className="status-badge danger">Poor</span>
            )}
          </div>
        </div>
        
        <div className="metric-card">
          <div className="metric-header">
            <Heart size={24} />
            <span>Financial Vibe</span>
          </div>
          <div className="metric-value" style={{ textTransform: 'capitalize' }}>
            {finalState.vibe.replace('_', ' ')}
          </div>
          <div className="metric-label">
            <VibeIndicator vibe={finalState.vibe} />
          </div>
        </div>
        
        <div className="metric-card">
          <div className="metric-header">
            <PieChart size={24} />
            <span>Risk Score</span>
          </div>
          <div className="metric-value">
            {report.risk_score !== undefined ? report.risk_score.toFixed(2) : 'N/A'}
          </div>
          <div className="metric-label">
            {!report.risk_score ? (
              <span className="status-badge warning">N/A</span>
            ) : report.risk_score < 0.3 ? (
              <span className="status-badge healthy">Low Risk</span>
            ) : report.risk_score < 0.6 ? (
              <span className="status-badge warning">Moderate Risk</span>
            ) : (
              <span className="status-badge danger">High Risk</span>
            )}
          </div>
        </div>
      </div>
      
      {/* Net Worth Chart */}
      <div className="chart-container">
        <h3 className="chart-title">
          <TrendingUp size={24} />
          Net Worth Trajectory
        </h3>
        <NetWorthChart data={trajectory} />
      </div>
      
      {/* Report Summary */}
      <div className="chart-container">
        <h3 className="chart-title">
          <AlertCircle size={24} />
          Simulation Summary
        </h3>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginTop: '1rem' }}>
          <div>
            <p><strong>Simulation Period:</strong></p>
            <p>
              {report.simulation_start ? new Date(report.simulation_start).toLocaleDateString() : 'N/A'} - {report.simulation_end ? new Date(report.simulation_end).toLocaleDateString() : 'N/A'}
            </p>
          </div>
          <div>
            <p><strong>Finality Score:</strong> {report.finality_score !== undefined ? report.finality_score.toFixed(2) : 'N/A'}</p>
            <p><strong>Health Score:</strong> {report.health_score !== undefined ? report.health_score.toFixed(2) : 'N/A'}</p>
          </div>
          <div>
            <p><strong>Total Asset Value:</strong> ${report.total_asset_value !== undefined ? report.total_asset_value.toLocaleString(undefined, { maximumFractionDigits: 2 }) : '0.00'}</p>
          </div>
          <div>
            <p><strong>Pet State:</strong> <span style={{ textTransform: 'capitalize' }}>{finalState.pet_state ? finalState.pet_state.replace('_', ' ') : 'N/A'}</span></p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
