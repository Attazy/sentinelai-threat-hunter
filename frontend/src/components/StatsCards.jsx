import React from 'react'
import './StatsCards.css'

function StatsCards({ stats }) {
  const cards = [
    {
      title: 'Total Logs',
      value: stats.total_logs || 0,
      icon: '📝',
      color: '#4a90e2'
    },
    {
      title: 'Total Threats',
      value: stats.total_threats || 0,
      icon: '⚠️',
      color: '#e74c3c'
    },
    {
      title: 'Last Hour',
      value: stats.threats_last_hour || 0,
      icon: '⏰',
      color: '#f39c12'
    },
    {
      title: 'Critical',
      value: stats.severity_breakdown?.critical || 0,
      icon: '🔴',
      color: '#ff4444'
    },
    {
      title: 'Detection Rate',
      value: `${stats.detection_rate || 0}%`,
      icon: '📊',
      color: '#2ecc71'
    },
    {
      title: 'Last 24h',
      value: stats.threats_last_24h || 0,
      icon: '📅',
      color: '#9b59b6'
    }
  ]

  return (
    <div className="stats-grid">
      {cards.map((card, index) => (
        <div 
          key={index} 
          className="stat-card"
          style={{ borderLeftColor: card.color }}
        >
          <div className="stat-icon">{card.icon}</div>
          <div className="stat-content">
            <h3>{card.title}</h3>
            <p className="stat-number" style={{ color: card.color }}>
              {card.value}
            </p>
          </div>
        </div>
      ))}
    </div>
  )
}

export default StatsCards
