import React, { useState, useEffect, useCallback } from 'react';
import api from '../api';

function EvaluationViewer({ sessionId, reportName, user }) {
  const [comparison, setComparison] = useState(null);
  const [reportData, setReportData] = useState(null);
  const [madConfig, setMadConfig] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [expandedGtRows, setExpandedGtRows] = useState(new Set());
  const [expandedDetRows, setExpandedDetRows] = useState(new Set());
  const [activeSessionTab, setActiveSessionTab] = useState('ground_truth'); // 'ground_truth', 'results', 'architecture', 'prompts'

  const loadComparison = useCallback(async () => {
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
      setExpandedGtRows(new Set());
      setExpandedDetRows(new Set());
    } catch (err) {
      console.error('Failed to load comparison:', err);
      setError(err.response?.data?.error || 'Failed to load evaluation data');
    } finally {
      setLoading(false);
    }
  }, [sessionId, reportName]);

  useEffect(() => {
    if (sessionId && reportName) {
      loadComparison();
    } else {
      setComparison(null);
      setReportData(null);
      setExpandedGtRows(new Set());
      setExpandedDetRows(new Set());
    }
  }, [sessionId, reportName, loadComparison]);

  const toggleGtRow = (index) => {
    const newSet = new Set(expandedGtRows);
    if (newSet.has(index)) {
      newSet.delete(index);
    } else {
      newSet.add(index);
    }
    setExpandedGtRows(newSet);
  };

  const toggleDetRow = (index) => {
    const newSet = new Set(expandedDetRows);
    if (newSet.has(index)) {
      newSet.delete(index);
    } else {
      newSet.add(index);
    }
    setExpandedDetRows(newSet);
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

  // Get metrics from comparison data
  const metrics = comparison.metrics || {
    gt_total: comparison.all_ground_truth?.length || 0,
    det_total: comparison.all_detections?.length || 0,
    tp: comparison.counts?.tp || 0,
    fp: comparison.counts?.fp || 0,
    fn: comparison.counts?.fn || 0,
    precision: 0,
    recall: 0,
    f1: 0
  };

  // Helper to format bias type for display
  const formatBiasType = (str) => {
    if (!str) return 'Unknown';
    return str.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
  };

  // Helper to get matched detection for a GT entry
  const getMatchedDetection = (gtIndex) => {
    const match = comparison.matches?.find(m => m.gt_index === gtIndex);
    if (match) {
      return comparison.all_detections?.[match.det_index];
    }
    return null;
  };

  // Helper to get matched GT for a detection entry
  const getMatchedGt = (detIndex) => {
    const match = comparison.matches?.find(m => m.det_index === detIndex);
    if (match) {
      return comparison.all_ground_truth?.[match.gt_index];
    }
    return null;
  };

  // Helper to find chunk debate info for a detection
  const getChunkDebateForDetection = (det) => {
    if (!comparison.chunk_debates) return null;

    // Try to find a matching chunk by looking at biases detected in each chunk
    for (const [chunkIdx, debate] of Object.entries(comparison.chunk_debates)) {
      const biasesInChunk = debate.biases_detected || [];
      for (const chunkBias of biasesInChunk) {
        if (chunkBias.category === det.category && chunkBias.bias_type === det.bias_type) {
          return { chunkIdx: parseInt(chunkIdx), ...debate };
        }
      }
    }
    return null;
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

      {/* Detection Results Tab - Side-by-Side Comparison */}
      {activeSessionTab === 'results' && (
        <div className="session-content">
          {/* Metrics Summary Card */}
          <div className="metrics-summary-card">
            <h2>Evaluation Metrics</h2>
            <div className="metrics-grid">
              <div className="metric-box metric-gt">
                <span className="metric-value">{metrics.gt_total}</span>
                <span className="metric-label">Ground Truth</span>
              </div>
              <div className="metric-box metric-det">
                <span className="metric-value">{metrics.det_total}</span>
                <span className="metric-label">Detections</span>
              </div>
              <div className="metric-box metric-tp">
                <span className="metric-value">{metrics.tp}</span>
                <span className="metric-label">True Positives</span>
              </div>
              <div className="metric-box metric-fp">
                <span className="metric-value">{metrics.fp}</span>
                <span className="metric-label">False Positives</span>
              </div>
              <div className="metric-box metric-fn">
                <span className="metric-value">{metrics.fn}</span>
                <span className="metric-label">False Negatives</span>
              </div>
            </div>
            <div className="metrics-scores">
              <div className="score-item">
                <span className="score-label">Precision:</span>
                <span className="score-value">{metrics.precision}%</span>
              </div>
              <div className="score-item">
                <span className="score-label">Recall:</span>
                <span className="score-value">{metrics.recall}%</span>
              </div>
              <div className="score-item">
                <span className="score-label">F1 Score:</span>
                <span className="score-value">{metrics.f1}%</span>
              </div>
            </div>
          </div>

          {/* Side-by-Side Comparison Table */}
          <div className="comparison-table-container">
            <div className="comparison-columns">
              {/* Ground Truth Column */}
              <div className="comparison-column gt-column">
                <div className="column-header">
                  <h3>Ground Truth ({metrics.gt_total})</h3>
                  <div className="column-legend">
                    <span className="legend-tp">Matched (TP)</span>
                    <span className="legend-fn">Missed (FN)</span>
                  </div>
                </div>
                <div className="column-content">
                  {comparison.all_ground_truth?.map((gt, idx) => (
                    <div
                      key={idx}
                      className={`comparison-row ${gt.matched ? 'row-tp' : 'row-fn'} ${expandedGtRows.has(idx) ? 'expanded' : ''}`}
                      onClick={() => toggleGtRow(idx)}
                    >
                      <div className="row-header">
                        <span className={`match-indicator ${gt.matched ? 'matched' : 'missed'}`}>
                          {gt.matched ? '✓' : '✗'}
                        </span>
                        <span className="bias-type">
                          {formatBiasType(gt.parsed_bias_type || gt.parsed_subcategory)}
                        </span>
                        <span className="expand-icon">{expandedGtRows.has(idx) ? '▼' : '▶'}</span>
                      </div>
                      {expandedGtRows.has(idx) && (
                        <div className="row-details">
                          <div className="detail-item">
                            <strong>Category:</strong> {gt.parsed_category}
                          </div>
                          {gt.parsed_subcategory && (
                            <div className="detail-item">
                              <strong>Subcategory:</strong> {gt.parsed_subcategory}
                            </div>
                          )}
                          {gt.text_span && (
                            <div className="detail-item">
                              <strong>Text Span:</strong>
                              <div className="text-span-preview">"{gt.text_span.substring(0, 200)}{gt.text_span.length > 200 ? '...' : ''}"</div>
                            </div>
                          )}
                          {gt.explanation && (
                            <div className="detail-item">
                              <strong>Explanation:</strong>
                              <div className="explanation-text">{gt.explanation}</div>
                            </div>
                          )}
                          {gt.matched && (
                            <div className="detail-item matched-with">
                              <strong>Matched with:</strong> {formatBiasType(getMatchedDetection(idx)?.bias_type)}
                            </div>
                          )}
                          {!gt.matched && (
                            <div className="detail-item missed-note">
                              <span className="fn-label">FALSE NEGATIVE</span> - Not detected by system
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  ))}
                  {(!comparison.all_ground_truth || comparison.all_ground_truth.length === 0) && (
                    <div className="no-items">No ground truth annotations</div>
                  )}
                </div>
              </div>

              {/* Detections Column */}
              <div className="comparison-column det-column">
                <div className="column-header">
                  <h3>Detections ({metrics.det_total})</h3>
                  <div className="column-legend">
                    <span className="legend-tp">Matched (TP)</span>
                    <span className="legend-fp">Extra (FP)</span>
                  </div>
                </div>
                <div className="column-content">
                  {comparison.all_detections?.map((det, idx) => (
                    <div
                      key={idx}
                      className={`comparison-row ${det.matched ? 'row-tp' : 'row-fp'} ${expandedDetRows.has(idx) ? 'expanded' : ''}`}
                      onClick={() => toggleDetRow(idx)}
                    >
                      <div className="row-header">
                        <span className={`match-indicator ${det.matched ? 'matched' : 'extra'}`}>
                          {det.matched ? '✓' : '✗'}
                        </span>
                        <span className="bias-type">
                          {formatBiasType(det.bias_type)}
                        </span>
                        <span className={`severity-badge severity-${det.severity}`}>
                          {det.severity}
                        </span>
                        <span className="expand-icon">{expandedDetRows.has(idx) ? '▼' : '▶'}</span>
                      </div>
                      {expandedDetRows.has(idx) && (
                        <div className="row-details">
                          <div className="detail-item">
                            <strong>Category:</strong> {formatBiasType(det.category)}
                          </div>
                          {det.affected_groups && (
                            <div className="detail-item">
                              <strong>Affected Groups:</strong> {det.affected_groups}
                            </div>
                          )}
                          {det.context_note && (
                            <div className="detail-item">
                              <strong>Context:</strong>
                              <div className="context-text">{det.context_note}</div>
                            </div>
                          )}
                          {det.evidence_phrases && det.evidence_phrases.length > 0 && (
                            <div className="detail-item">
                              <strong>Evidence:</strong>
                              <ul className="evidence-list">
                                {det.evidence_phrases.map((e, i) => (
                                  <li key={i}>"{e}"</li>
                                ))}
                              </ul>
                            </div>
                          )}
                          {det.matched && (
                            <div className="detail-item matched-with">
                              <strong>Matched with:</strong> {formatBiasType(getMatchedGt(idx)?.parsed_bias_type || getMatchedGt(idx)?.parsed_subcategory)}
                            </div>
                          )}
                          {!det.matched && (
                            <div className="detail-item fp-note">
                              <span className="fp-label">FALSE POSITIVE</span> - No matching ground truth
                            </div>
                          )}

                          {/* Chunk Debate Info - Moderator Reasoning & Agent Votes */}
                          {(() => {
                            const debate = getChunkDebateForDetection(det);
                            if (!debate) return null;
                            return (
                              <div className="chunk-debate-section">
                                <div className="debate-header">
                                  <strong>Multi-Agent Debate (Chunk {debate.chunkIdx}: {debate.section})</strong>
                                  <span className={`decision-badge decision-${debate.final_decision?.toLowerCase()}`}>
                                    {debate.final_decision}
                                  </span>
                                </div>

                                {/* Agent Quality Scores */}
                                {debate.agent_scores && Object.keys(debate.agent_scores).length > 0 && (
                                  <div className="agent-scores">
                                    <strong>Agent Quality Scores:</strong>
                                    <div className="scores-grid">
                                      {Object.entries(debate.agent_scores).map(([agent, score]) => (
                                        <div key={agent} className="score-item">
                                          <span className={`agent-icon agent-${agent.replace('agent_', '')}`}>
                                            {agent === 'agent_1' ? '🔴' : agent === 'agent_2' ? '🔵' : '🟢'}
                                          </span>
                                          <span className="agent-name">
                                            {agent === 'agent_1' ? 'Bias Hunter' : agent === 'agent_2' ? 'Policy Defender' : 'Equity Advocate'}
                                          </span>
                                          <span className={`score-value ${score < 0.5 ? 'low-score' : score >= 0.8 ? 'high-score' : ''}`}>
                                            {(score * 100).toFixed(0)}%
                                          </span>
                                        </div>
                                      ))}
                                    </div>
                                  </div>
                                )}

                                {/* Moderator Reasoning */}
                                {debate.moderator_reasoning && (
                                  <div className="moderator-reasoning">
                                    <strong>Moderator Reasoning:</strong>
                                    <div className="reasoning-text">{debate.moderator_reasoning}</div>
                                  </div>
                                )}

                                {/* Gemma Analysis */}
                                {debate.gemma_analysis && (
                                  <div className="gemma-analysis">
                                    <strong>Gemma Bias Trace:</strong>
                                    <div className="gemma-text">{debate.gemma_analysis}</div>
                                  </div>
                                )}
                              </div>
                            );
                          })()}
                        </div>
                      )}
                    </div>
                  ))}
                  {(!comparison.all_detections || comparison.all_detections.length === 0) && (
                    <div className="no-items">No biases detected</div>
                  )}
                </div>
              </div>
            </div>
          </div>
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
