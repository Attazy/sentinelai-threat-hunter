import { useState, useEffect } from 'react'
import Dashboard from './components/Dashboard'
import ThreatList from './components/ThreatList'
import StatsCards from './components/StatsCards'
import ThreatMap from './components/ThreatMap'
import './App.css'

const API_URL = 'http://localhost:8000'

function App() {
  const [threats, setThreats] = useState([])
  const [stats, setStats] = useState({})
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('all')
  const [autoRefresh, setAutoRefresh] = useState(true)

  useEffect(() => {
    fetchData()
    
    if (autoRefresh) {
      const interval = setInterval(fetchData, 5000)
      return () => clearInterval(interval)
    }
  }, [autoRefresh])

  const fetchData = async () => {
    try {
      const [threatsRes, statsRes] = await Promise.all([
        fetch(`${API_URL}/api/threats`),
        fetch(`${API_URL}/api/stats`)
      ])
      
      const threatsData = await threatsRes.json()
      const statsData = await statsRes.json()
      
      setThreats(threatsData.threats || [])
      setStats(statsData)
      setLoading(false)
    } catch (error) {
      console.error('Error fetching data:', error)
      setLoading(false)
    }
  }

  const filteredThreats = filter === 'all' 
    ? threats 
    : threats.filter(t => t.severity === filter)

  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <div className="logo-section">
            <h1>🛡️ SentinelAI</h1>
            <p>AI-Powered Threat Hunter</p>
          </div>
          <div className="header-controls">
            <button 
              className={`refresh-btn ${autoRefresh ? 'active' : ''}`}
              onClick={() => setAutoRefresh(!autoRefresh)}
            >
              {autoRefresh ? '⏸️ Pause' : '▶️ Auto Refresh'}
            </button>
            <button className="manual-refresh" onClick={fetchData}>
              🔄 Refresh
            </button>
          </div>
        </div>
      </header>

      <main className="main-content">
        <StatsCards stats={stats} />
        
        <div className="filter-section">
          <h3>Filter by Severity:</h3>
          <div className="filter-buttons">
            {['all', 'critical', 'high', 'medium', 'low'].map(severity => (
              <button
                key={severity}
                className={`filter-btn ${filter === severity ? 'active' : ''}`}
                onClick={() => setFilter(severity)}
              >
                {severity.charAt(0).toUpperCase() + severity.slice(1)}
              </button>
            ))}
          </div>
        </div>

        <ThreatMap threats={filteredThreats} />
        
        <ThreatList threats={filteredThreats} loading={loading} />
      </main>

      <footer className="footer">
        <p>SentinelAI v1.0.0 | {new Date().getFullYear()} | Open Source Threat Detection Platform</p>
      </footer>
    </div>
  )
}

export default App
