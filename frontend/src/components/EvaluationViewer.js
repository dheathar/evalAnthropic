import React, { useState, useEffect } from 'react';
import api from '../api';
import GroundTruthFrame from './GroundTruthFrame';
import DetectionFrame from './DetectionFrame';

function EvaluationViewer({ sessionId, reportName, user }) {
  const [comparison, setComparison] = useState(null);
  const [reportData, setReportData] = useState(null);
  const [madConfig, setMadConfig] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [currentBiasIndex, setCurrentBiasIndex] = useState(0);
  const [viewMode, setViewMode] = useState('true_positives'); // 'true_positives', 'false_negatives', 'false_positives'
  const [activeSessionTab, setActiveSessionTab] = useState('ground_truth'); // 'ground_truth', 'results', 'architecture', 'prompts'

  useEffect(() => {
    if (sessionId && reportName) {
      loadComparison();
    } else {
      setComparison(null);
      setReportData(null);
      setCurrentBiasIndex(0);
    }
  }, [sessionId, reportName]);

  const loadComparison = async () => {
    setLoading(true);
    setError(null);
    try {
      const [comparisonRes, documentRes, madConfigRes] = await Promise.all([
        api.get(`/sessions/${sessionId}/documents/${reportName}/comparison`),
        api.get(`/sessions/${sessionId}/documents/${reportName}`),
        api.get('/mad/configuration')
      ]);

      setComparison(comparisonRes.data);
      setReportData(documentRes.data);
      setMadConfig(madConfigRes.data);
      setCurrentBiasIndex(0);

      // Default to first available view with data
      if (comparisonRes.data.true_positives?.length > 0) {
        setViewMode('true_positives');
      } else if (comparisonRes.data.false_negatives?.length > 0) {
        setViewMode('false_negatives');
      } else if (comparisonRes.data.false_positives?.length > 0) {
        setViewMode('false_positives');
      }
    } catch (error) {
      console.error('Failed to load comparison:', error);
      setError(error.response?.data?.error || 'Failed to load evaluation data');
    } finally {
      setLoading(false);
    }
  };

  if (!reportName) {
    return (
      <div className="evaluation-viewer empty">
        <div className="empty-state">
          <div className="empty-icon">📊</div>
          <h2>Select a Report</h2>
          <p>Choose an evaluation from the list to view the comparison between ground truth and detection results.</p>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="evaluation-viewer loading">
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Loading evaluation data...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="evaluation-viewer error">
        <div className="error-state">
          <div className="error-icon">⚠️</div>
          <h2>Error Loading Data</h2>
          <p>{error}</p>
          <button onClick={loadComparison} className="btn-retry">
            Retry
          </button>
        </div>
      </div>
    );
  }

  if (!comparison) {
    return null;
  }

  const getCurrentBiases = () => {
    switch (viewMode) {
      case 'true_positives':
        return comparison.true_positives || [];
      case 'false_negatives':
        return comparison.false_negatives || [];
      case 'false_positives':
        return comparison.false_positives || [];
      default:
        return [];
    }
  };

  const currentBiases = getCurrentBiases();
  const currentBias = currentBiases[currentBiasIndex];

  const handlePrevious = () => {
    if (currentBiasIndex > 0) {
      setCurrentBiasIndex(currentBiasIndex - 1);
    }
  };

  const handleNext = () => {
    if (currentBiasIndex < currentBiases.length - 1) {
      setCurrentBiasIndex(currentBiasIndex + 1);
    }
  };

  const getViewModeLabel = () => {
    switch (viewMode) {
      case 'true_positives':
        return 'True Positives (TP)';
      case 'false_negatives':
        return 'False Negatives (FN)';
      case 'false_positives':
        return 'False Positives (FP)';
      default:
        return '';
    }
  };

  return (
    <div className="evaluation-viewer">
      {/* Session-Level Tabs */}
      <div className="session-tabs">
        <button
          className={`session-tab ${activeSessionTab === 'ground_truth' ? 'active' : ''}`}
          onClick={() => setActiveSessionTab('ground_truth')}
        >
          Ground Truth Document
        </button>
        <button
          className={`session-tab ${activeSessionTab === 'results' ? 'active' : ''}`}
          onClick={() => setActiveSessionTab('results')}
        >
          Detection Results
        </button>
        <button
          className={`session-tab ${activeSessionTab === 'architecture' ? 'active' : ''}`}
          onClick={() => setActiveSessionTab('architecture')}
        >
          Agent Architecture
        </button>
        <button
          className={`session-tab ${activeSessionTab === 'prompts' ? 'active' : ''}`}
          onClick={() => setActiveSessionTab('prompts')}
        >
          Prompts
        </button>
      </div>

      {/* Ground Truth Tab */}
      {activeSessionTab === 'ground_truth' && (
        <div className="session-content">
          {/* ALMP Design Specifications - Prominent Display */}
          {reportData?.ground_truth?.ALMP_design_specs && (
            <div className="almp-specifications-card">
              <h2>📋 ALMP Design Specifications</h2>
              <div className="specs-grid">
                <div className="spec-row">
                  <div className="spec-label">Policy Name:</div>
                  <div className="spec-value policy-name">
                    {reportData.ground_truth.ALMP_design_specs.policy_name}
                  </div>
                </div>
                <div className="spec-row">
                  <div className="spec-label">Policy Type:</div>
                  <div className="spec-value">
                    {reportData.ground_truth.ALMP_design_specs.policy_type}
                  </div>
                </div>
                <div className="spec-row">
                  <div className="spec-label">Target Group:</div>
                  <div className="spec-value target-group">
                    {reportData.ground_truth.ALMP_design_specs.target_group}
                  </div>
                </div>
                <div className="spec-row">
                  <div className="spec-label">Duration:</div>
                  <div className="spec-value">
                    {reportData.ground_truth.ALMP_design_specs.duration_months} months
                  </div>
                </div>
                <div className="spec-row">
                  <div className="spec-label">Implementing Agency:</div>
                  <div className="spec-value">
                    {reportData.ground_truth.ALMP_design_specs.implementing_agency}
                  </div>
                </div>
                {reportData.ground_truth.ALMP_design_specs.objectives && (
                  <div className="spec-row objectives-row">
                    <div className="spec-label">Objectives:</div>
                    <div className="spec-value">
                      <ul className="objectives-list">
                        {reportData.ground_truth.ALMP_design_specs.objectives.map((obj, idx) => (
                          <li key={idx}>{obj}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Policy Document */}
          <div className="policy-document">
            <h2>📄 ALMP Policy Report</h2>
            <div className="policy-text">
              <pre>{reportData?.ground_truth?.ALMP_report}</pre>
            </div>
          </div>

          {/* Ground Truth Annotations */}
          {reportData?.ground_truth?.ground_truth_bias_annotations && (
            <div className="ground-truth-annotations">
              <h2>🎯 Ground Truth Bias Annotations ({reportData.ground_truth.ground_truth_bias_annotations.length})</h2>
              <div className="annotations-list">
                {reportData.ground_truth.ground_truth_bias_annotations.map((annotation, idx) => (
                  <div key={idx} className="annotation-card">
                    <div className="annotation-header">
                      <span className="annotation-number">#{idx + 1}</span>
                      <span className="annotation-category">{annotation.category}</span>
                    </div>
                    <div className="annotation-text">
                      <strong>Text Span:</strong>
                      <p className="text-span">"{annotation.text_span}"</p>
                    </div>
                    <div className="annotation-explanation">
                      <strong>Explanation:</strong>
                      <p>{annotation.explanation}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Detection Results Tab */}
      {activeSessionTab === 'results' && (
        <div className="session-content">
          <div className="viewer-controls">
            <div className="view-mode-tabs">
              {comparison.true_positives?.length > 0 && (
                <button
                  className={`tab ${viewMode === 'true_positives' ? 'active' : ''}`}
                  onClick={() => {
                    setViewMode('true_positives');
                    setCurrentBiasIndex(0);
                  }}
                >
                  True Positives ({comparison.true_positives.length})
                </button>
              )}
              {comparison.false_negatives?.length > 0 && (
                <button
                  className={`tab ${viewMode === 'false_negatives' ? 'active' : ''}`}
                  onClick={() => {
                    setViewMode('false_negatives');
                    setCurrentBiasIndex(0);
                  }}
                >
                  False Negatives ({comparison.false_negatives.length})
                </button>
              )}
              {comparison.false_positives?.length > 0 && (
                <button
                  className={`tab ${viewMode === 'false_positives' ? 'active' : ''}`}
                  onClick={() => {
                    setViewMode('false_positives');
                    setCurrentBiasIndex(0);
                  }}
                >
                  False Positives ({comparison.false_positives.length})
                </button>
              )}
            </div>

            {currentBiases.length > 0 && (
              <div className="navigation-controls">
                <button
                  onClick={handlePrevious}
                  disabled={currentBiasIndex === 0}
                  className="btn-nav"
                >
                  ← Previous
                </button>
                <span className="position-indicator">
                  {currentBiasIndex + 1} / {currentBiases.length}
                </span>
                <button
                  onClick={handleNext}
                  disabled={currentBiasIndex >= currentBiases.length - 1}
                  className="btn-nav"
                >
                  Next →
                </button>
              </div>
            )}
          </div>

          {currentBiases.length === 0 ? (
            <div className="no-data-message">
              <p>No {getViewModeLabel().toLowerCase()} in this evaluation.</p>
            </div>
          ) : (
            <div className="parallel-frames">
              <GroundTruthFrame
                bias={currentBias.ground_truth}
                viewMode={viewMode}
                reportName={reportName}
                policyDocument={reportData?.ground_truth?.ALMP_report}
              />
              <DetectionFrame
                bias={currentBias.detected}
                viewMode={viewMode}
                reportName={reportName}
                user={user}
              />
            </div>
          )}
        </div>
      )}

      {/* Agent Architecture Tab */}
      {activeSessionTab === 'architecture' && madConfig && (
        <div className="session-content">
          <div className="architecture-view">
            <h2>Multi-Agent Debate (MAD) v3.1 Architecture</h2>
            <p className="description">{madConfig.description}</p>

            <div className="agents-grid-inline">
              {madConfig.agents.map((agent, idx) => (
                <div key={agent.id} className="agent-card-mini" style={{ borderColor: ['#e74c3c', '#3498db', '#2ecc71', '#9b59b6'][idx] }}>
                  <div className="agent-header-mini">
                    <span className="agent-icon">{['🔴', '🔵', '🟢', '🟣'][idx]}</span>
                    <div>
                      <h4>{agent.name}</h4>
                      <p className="role">{agent.role}</p>
                    </div>
                  </div>
                  <div className="agent-details-mini">
                    <div><strong>Temperature:</strong> {agent.temperature}</div>
                    <div><strong>Max Tokens:</strong> {agent.max_tokens}</div>
                    <div><strong>Vote Behavior:</strong> {agent.vote_behavior}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Prompts Tab */}
      {activeSessionTab === 'prompts' && madConfig && (
        <div className="session-content">
          <div className="prompts-view">
            <h2>Agent Prompts</h2>
            <p>These are the actual prompts sent to each agent during the evaluation.</p>

            {madConfig.agents.map((agent, idx) => (
              <div key={agent.id} className="prompt-section">
                <h3>{['🔴', '🔵', '🟢', '🟣'][idx]} {agent.name}</h3>

                <div className="prompt-block">
                  <h4>System Prompt:</h4>
                  <pre>{agent.persona}</pre>
                </div>

                <div className="prompt-block">
                  <h4>User Prompt Template:</h4>
                  <div className="template-info">
                    <strong>Variables:</strong> {agent.prompt_template.variables.join(', ')}
                  </div>
                  <pre>{agent.prompt_template.user_template}</pre>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default EvaluationViewer;
