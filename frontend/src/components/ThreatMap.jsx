import React from 'react'
import './ThreatMap.css'

function ThreatMap({ threats }) {
  const threatTypes = {}
  
  threats.forEach(threat => {
    threatTypes[threat.type] = (threatTypes[threat.type] || 0) + 1
  })

  const topThreats = Object.entries(threatTypes)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5)

  const severityCount = {
    critical: threats.filter(t => t.severity === 'critical').length,
    high: threats.filter(t => t.severity === 'high').length,
    medium: threats.filter(t => t.severity === 'medium').length,
    low: threats.filter(t => t.severity === 'low').length
  }

  return (
    <div className="threat-map-section">
      <h2>📊 Threat Analytics</h2>
      
      <div className="analytics-grid">
        <div className="analytics-card">
          <h3>Top Threat Types</h3>
          <div className="threat-types-list">
            {topThreats.length > 0 ? (
              topThreats.map(([type, count], index) => (
                <div key={index} className="threat-type-item">
                  <div className="type-info">
                    <span className="type-rank">#{index + 1}</span>
                    <span className="type-name">{type}</span>
                  </div>
                  <div className="type-count">
                    <span className="count-number">{count}</span>
                    <div className="count-bar">
                      <div 
                        className="count-fill"
                        style={{ 
                          width: `${(count / threats.length) * 100}%`,
                          background: `hsl(${index * 60}, 70%, 50%)`
                        }}
                      ></div>
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <p className="no-data">No threat data available</p>
            )}
          </div>
        </div>

        <div className="analytics-card">
          <h3>Severity Distribution</h3>
          <div className="severity-chart">
            {Object.entries(severityCount).map(([severity, count]) => {
              const colors = {
                critical: '#dc3545',
                high: '#fd7e14',
                medium: '#ffc107',
                low: '#28a745'
              }
              const total = threats.length || 1
              const percentage = ((count / total) * 100).toFixed(1)
              
              return (
                <div key={severity} className="severity-item">
                  <div className="severity-label">
                    <span className="severity-name">{severity}</span>
                    <span className="severity-percentage">{percentage}%</span>
                  </div>
                  <div className="severity-bar">
                    <div 
                      className="severity-fill"
                      style={{ 
                        width: `${percentage}%`,
                        background: colors[severity]
                      }}
                    ></div>
                  </div>
                  <span className="severity-count">{count} threats</span>
                </div>
              )
            })}
          </div>
        </div>
      </div>
    </div>
  )
}

export default ThreatMap
