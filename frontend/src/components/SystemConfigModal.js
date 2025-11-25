import React, { useState, useEffect } from 'react';
import api from '../api';
import '../styles/SystemConfigModal.css';

function SystemConfigModal({ isOpen, onClose }) {
  const [config, setConfig] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('agents'); // 'agents', 'consensus', 'taxonomy'

  useEffect(() => {
    if (isOpen && !config) {
      loadConfiguration();
    }
  }, [isOpen]);

  const loadConfiguration = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.get('/mad/configuration');
      setConfig(response.data);
    } catch (error) {
      console.error('Failed to load MAD configuration:', error);
      setError(error.response?.data?.error || 'Failed to load configuration');
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content system-config-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>MAD System Configuration</h2>
          <button className="btn-close" onClick={onClose}>×</button>
        </div>

        {loading && (
          <div className="loading-state">
            <div className="spinner"></div>
            <p>Loading configuration...</p>
          </div>
        )}

        {error && (
          <div className="error-state">
            <p>{error}</p>
            <button onClick={loadConfiguration} className="btn-retry">Retry</button>
          </div>
        )}

        {config && (
          <>
            <div className="config-overview">
              <h3>{config.system_name}</h3>
              <p className="description">{config.description}</p>
              <div className="stats-row">
                <div className="stat">
                  <strong>{config.taxonomy_stats.total_categories}</strong>
                  <span>Categories</span>
                </div>
                <div className="stat">
                  <strong>{config.taxonomy_stats.total_subcategories}</strong>
                  <span>Subcategories</span>
                </div>
                <div className="stat">
                  <strong>{config.taxonomy_stats.total_bias_types}</strong>
                  <span>Bias Types</span>
                </div>
              </div>
            </div>

            <div className="config-tabs">
              <button
                className={`tab ${activeTab === 'agents' ? 'active' : ''}`}
                onClick={() => setActiveTab('agents')}
              >
                Agents ({config.agents.length})
              </button>
              <button
                className={`tab ${activeTab === 'consensus' ? 'active' : ''}`}
                onClick={() => setActiveTab('consensus')}
              >
                Consensus Rules
              </button>
              <button
                className={`tab ${activeTab === 'evidence' ? 'active' : ''}`}
                onClick={() => setActiveTab('evidence')}
              >
                Evidence Weights
              </button>
              <button
                className={`tab ${activeTab === 'taxonomy' ? 'active' : ''}`}
                onClick={() => setActiveTab('taxonomy')}
              >
                Taxonomy
              </button>
            </div>

            <div className="config-content">
              {activeTab === 'agents' && (
                <div className="agents-grid">
                  {config.agents.map((agent, idx) => (
                    <AgentCard key={agent.id} agent={agent} index={idx} />
                  ))}
                </div>
              )}

              {activeTab === 'consensus' && (
                <div className="consensus-section">
                  <div className="consensus-rules">
                    <h4>Decision Matrix</h4>
                    <table className="consensus-table">
                      <thead>
                        <tr>
                          <th>Pattern</th>
                          <th>Outcome</th>
                          <th>Required Evidence</th>
                          <th>Description</th>
                        </tr>
                      </thead>
                      <tbody>
                        {config.consensus_rules.map((rule, idx) => (
                          <tr key={idx} className={`outcome-${rule.outcome.toLowerCase()}`}>
                            <td><code>{rule.pattern}</code></td>
                            <td><span className={`badge badge-${rule.outcome.toLowerCase()}`}>{rule.outcome}</span></td>
                            <td>{rule.required_evidence}</td>
                            <td>{rule.description}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  <div className="high-bar-requirements">
                    <h4>High Bar Requirements for BIAS Determination</h4>
                    <p>All of the following must be met:</p>
                    <ul>
                      {config.high_bar_requirements.map((req, idx) => (
                        <li key={idx}>{req}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}

              {activeTab === 'evidence' && (
                <div className="evidence-weights-section">
                  <h4>Evidence Weighting System</h4>
                  <p>Different types of evidence are weighted to calculate final bias scores:</p>
                  <div className="weights-grid">
                    {Object.entries(config.evidence_weights).map(([key, weight]) => (
                      <div key={key} className="weight-card">
                        <div className="weight-header">
                          <span className="weight-name">{key.replace(/_/g, ' ')}</span>
                          <span className="weight-multiplier">{weight.multiplier}x</span>
                        </div>
                        <div className="weight-bar">
                          <div
                            className="weight-bar-fill"
                            style={{ width: `${(weight.multiplier / 10) * 100}%` }}
                          />
                        </div>
                        <p className="weight-description">{weight.description}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {activeTab === 'taxonomy' && (
                <div className="taxonomy-section">
                  <h4>Bias Taxonomy</h4>
                  <p>{config.taxonomy_stats.total_categories} categories, {config.taxonomy_stats.total_subcategories} subcategories, {config.taxonomy_stats.total_bias_types} bias types</p>
                  <div className="taxonomy-browser">
                    {Object.entries(config.taxonomy).map(([category, subcategories]) => (
                      <TaxonomyCategory
                        key={category}
                        category={category}
                        subcategories={subcategories}
                      />
                    ))}
                  </div>
                </div>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function AgentCard({ agent, index }) {
  const [expanded, setExpanded] = useState(false);

  const agentColors = ['#e74c3c', '#3498db', '#2ecc71', '#9b59b6'];
  const agentIcons = ['🔴', '🔵', '🟢', '🟣'];

  return (
    <div className="agent-card" style={{ borderColor: agentColors[index] }}>
      <div className="agent-header">
        <div className="agent-icon">{agentIcons[index]}</div>
        <div className="agent-info">
          <h4>{agent.name}</h4>
          <p className="agent-role">{agent.role}</p>
        </div>
      </div>

      <div className="agent-details">
        <div className="detail-row">
          <span>Temperature:</span>
          <strong>{agent.temperature}</strong>
        </div>
        <div className="detail-row">
          <span>Max Tokens:</span>
          <strong>{agent.max_tokens}</strong>
        </div>
      </div>

      <div className="agent-behavior">
        <strong>Vote Behavior:</strong>
        <p>{agent.vote_behavior}</p>
      </div>

      <button
        className="btn-expand"
        onClick={() => setExpanded(!expanded)}
      >
        {expanded ? 'Hide Persona' : 'View Persona'}
      </button>

      {expanded && (
        <div className="agent-persona">
          <h5>System Persona:</h5>
          <pre>{agent.persona}</pre>

          <h5>Prompt Template:</h5>
          <div className="prompt-preview">
            <strong>Variables:</strong> {agent.prompt_template.variables.join(', ')}
          </div>
        </div>
      )}
    </div>
  );
}

function TaxonomyCategory({ category, subcategories }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="taxonomy-category">
      <div
        className="category-header"
        onClick={() => setExpanded(!expanded)}
      >
        <span className="expand-icon">{expanded ? '▼' : '▶'}</span>
        <h5>{category.replace(/_/g, ' ')}</h5>
        <span className="subcategory-count">{Object.keys(subcategories).length} subcategories</span>
      </div>

      {expanded && (
        <div className="subcategories">
          {Object.entries(subcategories).map(([subcat, types]) => (
            <div key={subcat} className="subcategory">
              <h6>{subcat.replace(/_/g, ' ')}</h6>
              <div className="bias-types">
                {types.map((type, idx) => (
                  <span key={idx} className="bias-type-tag">
                    {type.replace(/_/g, ' ')}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default SystemConfigModal;
