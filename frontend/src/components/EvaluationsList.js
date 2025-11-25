import React, { useState, useEffect } from 'react';
import api from '../api';

function EvaluationsList({ selectedReport, selectedSession, onSelectDocument }) {
  const [sessions, setSessions] = useState([]);
  const [expandedSessions, setExpandedSessions] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadSessions();
  }, []);

  const loadSessions = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.get('/sessions');
      setSessions(response.data);

      // Auto-expand the first session
      if (response.data.length > 0) {
        const firstSessionId = response.data[0].session_id;
        setExpandedSessions({ [firstSessionId]: true });
      }
    } catch (error) {
      console.error('Failed to load sessions:', error);
      setError('Failed to load evaluation sessions');
    } finally {
      setLoading(false);
    }
  };

  const toggleSession = (sessionId) => {
    setExpandedSessions(prev => ({
      ...prev,
      [sessionId]: !prev[sessionId]
    }));
  };

  const formatReportName = (name) => {
    return name
      .replace(/_/g, ' ')
      .split(' ')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ');
  };

  const formatDate = (timestamp) => {
    if (!timestamp) return 'Unknown date';
    const date = new Date(timestamp);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  };

  const formatTime = (timestamp) => {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
  };

  const getModelBadgeColor = (model) => {
    if (model && model.toLowerCase().includes('llama')) return '#e67e22';
    if (model && model.toLowerCase().includes('gpt-4o')) return '#3498db';
    return '#95a5a6';
  };

  if (loading) {
    return (
      <div className="evaluations-list">
        <div className="list-header">
          <h3>Evaluation Sessions</h3>
        </div>
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Loading sessions...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="evaluations-list">
        <div className="list-header">
          <h3>Evaluation Sessions</h3>
        </div>
        <div className="error-state">
          <p>{error}</p>
          <button onClick={loadSessions} className="btn-retry">Retry</button>
        </div>
      </div>
    );
  }

  return (
    <div className="evaluations-list">
      <div className="list-header">
        <h3>Evaluation Sessions</h3>
        <div className="count-badge">{sessions.length}</div>
      </div>

      <div className="sessions-container">
        {sessions.map(session => {
          const isExpanded = expandedSessions[session.session_id];
          const modelColor = getModelBadgeColor(session.model);

          return (
            <div key={session.session_id} className="session-group">
              {/* Session Header - Collapsible */}
              <div
                className={`session-group-header ${isExpanded ? 'expanded' : ''}`}
                onClick={() => toggleSession(session.session_id)}
              >
                <div className="expand-icon">
                  {isExpanded ? '▼' : '▶'}
                </div>
                <div className="session-info">
                  <div className="session-name">{session.session_name}</div>
                  <div className="session-badges">
                    <span
                      className="model-badge"
                      style={{ backgroundColor: modelColor }}
                    >
                      {session.model}
                    </span>
                    <span className="version-badge">MAD v{session.mad_version}</span>
                    <span className="doc-count-badge">{session.document_count} docs</span>
                  </div>
                  <div className="session-timestamp">
                    {formatDate(session.timestamp)} {formatTime(session.timestamp)}
                  </div>
                </div>
              </div>

              {/* Documents List - Expandable */}
              {isExpanded && (
                <div className="documents-list">
                  {session.documents.map(docName => {
                    const isSelected = selectedReport === docName && selectedSession === session.session_id;
                    return (
                      <div
                        key={docName}
                        className={`document-item ${isSelected ? 'selected' : ''}`}
                        onClick={(e) => {
                          e.stopPropagation();
                          onSelectDocument(session.session_id, docName);
                        }}
                      >
                        <div className="document-icon">📄</div>
                        <div className="document-name">
                          {formatReportName(docName)}
                        </div>
                        {isSelected && <div className="selected-indicator">✓</div>}
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {sessions.length === 0 && (
        <div className="empty-state">
          <p>No evaluation sessions found</p>
          <p className="help-text">Run detection sessions to see results here</p>
        </div>
      )}
    </div>
  );
}

export default EvaluationsList;
