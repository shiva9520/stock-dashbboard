import { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from 'recharts';
import { TrendingUp, TrendingDown, Activity, DollarSign, ListFilter, Cpu } from 'lucide-react';
import './index.css';

const API_BASE = import.meta.env.DEV ? 'http://localhost:8000/api' : '/api';

function App() {
  const [companies, setCompanies] = useState([]);
  const [selectedSymbol, setSelectedSymbol] = useState(null);
  const [stockData, setStockData] = useState([]);
  const [summary, setSummary] = useState(null);
  const [days, setDays] = useState(30);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${API_BASE}/companies`)
      .then(res => res.json())
      .then(data => {
        setCompanies(data);
        if (data.length > 0) {
          setSelectedSymbol(data[0].Symbol);
        }
      })
      .catch(err => console.error(err));
  }, []);

  useEffect(() => {
    if (!selectedSymbol) return;

    setLoading(true);
    
    // Fetch Graph Data
    fetch(`${API_BASE}/data/${selectedSymbol}?days=${days}`)
      .then(res => res.json())
      .then(data => {
        // Format dates for display
        const formattedData = data.map(item => ({
          ...item,
          displayDate: new Date(item.Date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
        }));
        setStockData(formattedData);
      })
      .catch(err => console.error(err));

    // Fetch Summary
    fetch(`${API_BASE}/summary/${selectedSymbol}`)
      .then(res => res.json())
      .then(data => {
        setSummary(data);
        setLoading(false);
      })
      .catch(err => console.error(err));

  }, [selectedSymbol, days]);

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="custom-tooltip">
          <p className="tooltip-label">{label}</p>
          <p className="tooltip-item">
            Close: <span style={{ color: payload[0].color }}>${payload[0].value.toFixed(2)}</span>
          </p>
          {payload[1] && (
            <p className="tooltip-item" style={{ fontSize: '0.8rem', marginTop: '4px' }}>
              7-day MA: <span style={{ color: payload[1].color }}>${payload[1].value.toFixed(2)}</span>
            </p>
          )}
        </div>
      );
    }
    return null;
  };

  const renderStats = () => {
    if (!summary) return null;

    const isPositive = summary.latest_daily_return >= 0;
    
    return (
      <div className="dashboard-header">
        <div className="glass-card stat-card">
          <div className="stat-label">Current Price</div>
          <div className="stat-value flex-align">
            ${summary.current_price?.toFixed(2)}
            <span style={{ fontSize: '1rem', marginLeft: '8px' }} className={isPositive ? 'text-success' : 'text-danger'}>
              {isPositive ? <TrendingUp size={20} /> : <TrendingDown size={20} />}
              {(summary.latest_daily_return * 100).toFixed(2)}%
            </span>
          </div>
        </div>
        
        <div className="glass-card stat-card">
          <div className="stat-label">52-Week High/Low</div>
          <div className="stat-value">
            <span className="text-success">${summary['52_week_high']?.toFixed(2)}</span>
            <span style={{ fontSize: '1rem', color: 'var(--text-secondary)', margin: '0 8px' }}>/</span>
            <span className="text-danger">${summary['52_week_low']?.toFixed(2)}</span>
          </div>
        </div>
        
        <div className="glass-card stat-card">
          <div className="stat-label">Volatility Score (30d)</div>
          <div className="stat-value">
            {(summary.latest_volatility_score * 100).toFixed(2)}%
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="app-container">
      {/* Sidebar */}
      <aside className="sidebar glass-panel" style={{ padding: '1.5rem' }}>
        <div className="brand">
          <h1>JARNOX<span style={{ fontWeight: 300 }}>Analytics</span></h1>
          <p>Stock Data Intelligence</p>
        </div>
        
        <h3 style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', marginTop: '1rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
          Companies
        </h3>
        
        <div className="company-list">
          {companies.map(company => (
            <div 
              key={company.Symbol}
              className={`company-item ${selectedSymbol === company.Symbol ? 'active' : ''}`}
              onClick={() => setSelectedSymbol(company.Symbol)}
            >
              <div>
                <div className="company-item-symbol">{company.Symbol}</div>
                <div className="company-item-name">{company.Name}</div>
              </div>
              <Activity size={18} color={selectedSymbol === company.Symbol ? 'var(--accent-primary)' : 'var(--text-secondary)'} />
            </div>
          ))}
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        {renderStats()}

        <div className="chart-container glass-panel">
          <div className="chart-header">
            <div>
              <h2>{selectedSymbol} Performance</h2>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>Closing Price & Moving Average</p>
            </div>
            <div className="filters">
              {[7, 30, 90, 180].map(d => (
                <button
                  key={d}
                  className={`filter-btn ${days === d ? 'active' : ''}`}
                  onClick={() => setDays(d)}
                >
                  {d}D
                </button>
              ))}
            </div>
          </div>

          <div style={{ flex: 1, minHeight: 0 }}>
            {loading ? (
              <div className="loader-container">
                <div className="spinner"></div>
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={stockData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                  <defs>
                    <linearGradient id="colorClose" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="var(--accent-primary)" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="var(--accent-primary)" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border-glass)" vertical={false} />
                  <XAxis 
                    dataKey="displayDate" 
                    stroke="var(--text-secondary)" 
                    fontSize={12} 
                    tickLine={false}
                    axisLine={false}
                    minTickGap={20}
                  />
                  <YAxis 
                    stroke="var(--text-secondary)" 
                    fontSize={12}
                    tickLine={false}
                    axisLine={false}
                    tickFormatter={val => `$${val}`}
                    domain={['auto', 'auto']}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Area 
                    type="monotone" 
                    dataKey="Close" 
                    stroke="var(--accent-primary)" 
                    strokeWidth={3}
                    fillOpacity={1} 
                    fill="url(#colorClose)" 
                  />
                  <Line 
                    type="monotone" 
                    dataKey="MA_7" 
                    stroke="#8b5cf6" 
                    strokeWidth={2}
                    dot={false}
                    strokeDasharray="5 5"
                  />
                </AreaChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
