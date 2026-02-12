import React, { useState } from 'react';
import axios from 'axios';
import { Save, X, Loader } from 'lucide-react';

// Use environment variable for production, fallback to localhost for development
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

function SimulationForm({ onSubmit, onCancel }) {
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    start_date: '2024-01-01',
    end_date: '2024-12-31',
    seed: 42,
    base_currency: 'USD',
    initial_cash_usd: 10000,
    initial_cash_eur: 0,
    initial_liabilities: 5000,
    credit_score: 700
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const requestData = {
        config: {
          start_date: formData.start_date,
          end_date: formData.end_date,
          seed: parseInt(formData.seed),
          base_currency: formData.base_currency
        },
        initial_state: {
          liquid_assets: {
            USD: parseFloat(formData.initial_cash_usd),
            EUR: parseFloat(formData.initial_cash_eur)
          },
          liabilities: {
            loan: parseFloat(formData.initial_liabilities)
          },
          credit_score: parseFloat(formData.credit_score)
        },
        assets: [],
        currency_pairs: [
          {
            from_currency: 'EUR',
            to_currency: 'USD',
            base_rate: 1.10,
            volatility: 0.005
          },
          {
            from_currency: 'USD',
            to_currency: 'EUR',
            base_rate: 0.91,
            volatility: 0.005
          }
        ]
      };

      const response = await axios.post(`${API_URL}/simulations`, requestData);
      
      onSubmit({
        ...response.data,
        created_at: new Date().toISOString()
      });
    } catch (error) {
      console.error('Error creating simulation:', error);
      alert('Failed to create simulation. Please check the console for details.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form className="simulation-form" onSubmit={handleSubmit}>
      <h2 className="form-title">Create New Simulation</h2>
      
      <div className="form-row">
        <div className="form-group">
          <label htmlFor="start_date">Start Date</label>
          <input
            type="date"
            id="start_date"
            name="start_date"
            value={formData.start_date}
            onChange={handleChange}
            required
          />
        </div>
        
        <div className="form-group">
          <label htmlFor="end_date">End Date</label>
          <input
            type="date"
            id="end_date"
            name="end_date"
            value={formData.end_date}
            onChange={handleChange}
            required
          />
        </div>
      </div>
      
      <div className="form-row">
        <div className="form-group">
          <label htmlFor="seed">Random Seed</label>
          <input
            type="number"
            id="seed"
            name="seed"
            value={formData.seed}
            onChange={handleChange}
            required
          />
        </div>
        
        <div className="form-group">
          <label htmlFor="base_currency">Base Currency</label>
          <select
            id="base_currency"
            name="base_currency"
            value={formData.base_currency}
            onChange={handleChange}
            required
          >
            <option value="USD">USD</option>
            <option value="EUR">EUR</option>
            <option value="GBP">GBP</option>
          </select>
        </div>
      </div>
      
      <div className="form-row">
        <div className="form-group">
          <label htmlFor="initial_cash_usd">Initial Cash (USD)</label>
          <input
            type="number"
            id="initial_cash_usd"
            name="initial_cash_usd"
            value={formData.initial_cash_usd}
            onChange={handleChange}
            step="0.01"
            required
          />
        </div>
        
        <div className="form-group">
          <label htmlFor="initial_cash_eur">Initial Cash (EUR)</label>
          <input
            type="number"
            id="initial_cash_eur"
            name="initial_cash_eur"
            value={formData.initial_cash_eur}
            onChange={handleChange}
            step="0.01"
          />
        </div>
      </div>
      
      <div className="form-row">
        <div className="form-group">
          <label htmlFor="initial_liabilities">Initial Liabilities</label>
          <input
            type="number"
            id="initial_liabilities"
            name="initial_liabilities"
            value={formData.initial_liabilities}
            onChange={handleChange}
            step="0.01"
            required
          />
        </div>
        
        <div className="form-group">
          <label htmlFor="credit_score">Credit Score</label>
          <input
            type="number"
            id="credit_score"
            name="credit_score"
            value={formData.credit_score}
            onChange={handleChange}
            min="300"
            max="850"
            required
          />
        </div>
      </div>
      
      <div className="form-actions">
        <button type="submit" className="btn btn-primary" disabled={loading}>
          {loading ? (
            <>
              <span className="loading-spinner"></span>
              Running Simulation...
            </>
          ) : (
            <>
              <Save size={18} />
              Create Simulation
            </>
          )}
        </button>
        
        <button type="button" className="btn btn-secondary" onClick={onCancel} disabled={loading}>
          <X size={18} />
          Cancel
        </button>
      </div>
    </form>
  );
}

export default SimulationForm;
