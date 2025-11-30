import React, { useState } from 'react'
import './ThreatList.css'

function ThreatList({ threats, loading }) {
  const [selectedThreat, setSelectedThreat] = useState(null)
  
  const handleInvestigate = (threat) => {
    setSelectedThreat(threat)
  }
  
  const closeModal = () => {
    setSelectedThreat(null)
  }
  
  if (loading) {
    return (
      <div className="threats-section">
        <h2>Recent Threats</h2>
        <div className="loading">
          <div className="spinner"></div>
          <p>Loading threats...</p>
        </div>
      </div>
    )
  }

  if (threats.length === 0) {
    return (
      <div className="threats-section">
        <h2>Recent Threats</h2>
        <div className="no-threats">
          <div className="no-threats-icon">✅</div>
          <h3>All Clear!</h3>
          <p>No threats detected. System is monitoring...</p>
        </div>
      </div>
    )
  }

  const getSeverityColor = (severity) => {
    const colors = {
      critical: '#dc3545',
      high: '#fd7e14',
      medium: '#ffc107',
      low: '#28a745'
    }
    return colors[severity] || '#6c757d'
  }

  const getSeverityIcon = (severity) => {
    const icons = {
      critical: '🔴',
      high: '🟠',
      medium: '🟡',
      low: '🟢'
    }
    return icons[severity] || '⚪'
  }

  return (
    <div className="threats-section">
      <div className="section-header">
        <h2>🎯 Detected Threats</h2>
        <span className="threat-count">{threats.length} threats</span>
      </div>
      
      <div className="threats-list">
        {threats.slice().reverse().map((threat, index) => (
          <div key={threat.id || index} className="threat-card" data-severity={threat.severity}>
            <div className="threat-header">
              <div className="threat-severity">
                <span className="severity-icon">{getSeverityIcon(threat.severity)}</span>
                <span 
                  className="severity-badge"
                  style={{ backgroundColor: getSeverityColor(threat.severity) }}
                >
                  {threat.severity.toUpperCase()}
                </span>
              </div>
              <span className="threat-score">
                Risk Score: {(threat.score * 100).toFixed(0)}%
              </span>
            </div>

            <div className="threat-content">
              <h3 className="threat-type">{threat.type}</h3>
              <p className="threat-description">{threat.description}</p>
              
              {threat.mitre_technique && (
                <div className="mitre-badge">
                  <span className="badge-label">MITRE ATT&CK</span>
                  <span className="badge-value">{threat.mitre_technique}</span>
                </div>
              )}

              {threat.recommendation && (
                <div className="recommendation">
                  <strong>💡 Recommendation:</strong>
                  <p>{threat.recommendation}</p>
                </div>
              )}
            </div>

            <div className="threat-footer">
              <div className="threat-meta">
                <span className="meta-item">
                  <span className="meta-icon">📍</span>
                  Source: <strong>{threat.source}</strong>
                </span>
                {threat.destination && (
                  <span className="meta-item">
                    <span className="meta-icon">🎯</span>
                    Target: <strong>{threat.destination}</strong>
                  </span>
                )}
                <span className="meta-item">
                  <span className="meta-icon">🕐</span>
                  {new Date(threat.timestamp).toLocaleString()}
                </span>
              </div>
              <button 
                className="investigate-btn"
                onClick={() => handleInvestigate(threat)}
              >
                Investigate →
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Investigation Modal */}
      {selectedThreat && (
        <div className="modal-overlay" onClick={closeModal}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>🔍 Threat Investigation</h2>
              <button className="close-btn" onClick={closeModal}>×</button>
            </div>
            
            <div className="modal-body">
              <div className="investigation-section">
                <h3>Threat Overview</h3>
                <div className="info-grid">
                  <div className="info-item">
                    <span className="info-label">Type:</span>
                    <span className="info-value">{selectedThreat.type}</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Severity:</span>
                    <span 
                      className="info-value severity-badge"
                      style={{ backgroundColor: getSeverityColor(selectedThreat.severity) }}
                    >
                      {selectedThreat.severity.toUpperCase()}
                    </span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Risk Score:</span>
                    <span className="info-value">{(selectedThreat.score * 100).toFixed(1)}%</span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Threat ID:</span>
                    <span className="info-value">#{selectedThreat.id}</span>
                  </div>
                </div>
              </div>

              <div className="investigation-section">
                <h3>Network Information</h3>
                <div className="info-grid">
                  <div className="info-item">
                    <span className="info-label">Source IP:</span>
                    <span className="info-value highlight">{selectedThreat.source}</span>
                  </div>
                  {selectedThreat.destination && (
                    <div className="info-item">
                      <span className="info-label">Destination IP:</span>
                      <span className="info-value highlight">{selectedThreat.destination}</span>
                    </div>
                  )}
                  <div className="info-item">
                    <span className="info-label">Timestamp:</span>
                    <span className="info-value">
                      {new Date(selectedThreat.timestamp).toLocaleString('en-US', {
                        dateStyle: 'medium',
                        timeStyle: 'medium'
                      })}
                    </span>
                  </div>
                </div>
              </div>

              <div className="investigation-section">
                <h3>MITRE ATT&CK Framework</h3>
                <div className="mitre-detail">
                  <span className="mitre-badge-large">
                    {selectedThreat.mitre_technique || 'N/A'}
                  </span>
                </div>
              </div>

              <div className="investigation-section">
                <h3>Description</h3>
                <p className="description-text">{selectedThreat.description}</p>
              </div>

              <div className="investigation-section">
                <h3>💡 Security Recommendation</h3>
                <div className="recommendation-box">
                  {selectedThreat.recommendation}
                </div>
              </div>

              <div className="investigation-section">
                <h3>Raw Log Data</h3>
                <pre className="raw-log">
                  {JSON.stringify(selectedThreat.raw_log, null, 2)}
                </pre>
              </div>
            </div>

            <div className="modal-footer">
              <button className="action-btn block-btn">🚫 Block Source IP</button>
              <button className="action-btn quarantine-btn">🔒 Quarantine</button>
              <button className="action-btn export-btn">📥 Export Report</button>
              <button className="action-btn close-modal-btn" onClick={closeModal}>Close</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default ThreatList
