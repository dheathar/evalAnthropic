import React, { useState } from 'react';
import api from '../api';

function DetectionFrame({ bias, viewMode, reportName, user }) {
  const [showMAD, setShowMAD] = useState(false);
  const [madData, setMadData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [annotation, setAnnotation] = useState('');
  const [saving, setSaving] = useState(false);

  const loadMADAnalysis = async () => {
    if (madData) {
      setShowMAD(!showMAD);
      return;
    }

    setLoading(true);
    try {
      const response = await api.get(`/reports/${reportName}/detection`);
      setMadData(response.data);
      setShowMAD(true);
    } catch (error) {
      console.error('Failed to load MAD analysis:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSaveAnnotation = async () => {
    if (!annotation.trim()) return;

    setSaving(true);
    try {
      await api.post(`/annotations`, {
        report_name: reportName,
        bias_type: bias?.bias_type,
        annotation: annotation,
        view_mode: viewMode
      });
      alert('Annotation saved successfully!');
      setAnnotation('');
    } catch (error) {
      console.error('Failed to save annotation:', error);
      alert('Failed to save annotation. Please try again.');
    } finally {
      setSaving(false);
    }
  };

  if (!bias) {
    return (
      <div className="detection-frame">
        <div className="frame-header">
          <h2>Detection Result</h2>
          <div className="frame-badge det-badge">MAD v3.1</div>
        </div>
        <div className="frame-content">
          <p className="no-data">No detection result available for this item.</p>
        </div>
      </div>
    );
  }

  const getBiasTypeDisplay = () => {
    if (bias.bias_type) {
      return bias.bias_type.replace(/_/g, ' ');
    }
    return 'Unknown';
  };

  const getCategoryDisplay = () => {
    if (bias.category) {
      return bias.category.replace(/_/g, ' ');
    }
    return 'Unknown';
  };

  const getSeverityClass = () => {
    if (!bias.severity) return '';
    return `severity-${bias.severity.toLowerCase()}`;
  };

  return (
    <div className="detection-frame">
      <div className="frame-header">
        <h2>Detection Result</h2>
        <div className="frame-badge det-badge">MAD v3.1</div>
      </div>

      <div className="frame-content">
        {/* Classification Labels */}
        <div className="section">
          <h3>Detected Classification</h3>
          <div className="field-group">
            <div className="field">
              <label>Bias Type:</label>
              <div className="value bias-type-value detected">
                {getBiasTypeDisplay()}
              </div>
            </div>
            <div className="field">
              <label>Category:</label>
              <div className="value category-value detected">
                {getCategoryDisplay()}
              </div>
            </div>
            {bias.severity && (
              <div className="field">
                <label>Severity:</label>
                <div className={`value severity-badge ${getSeverityClass()}`}>
                  {bias.severity}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Evidence from Policy */}
        {(bias.evidence_phrases && bias.evidence_phrases.length > 0) && (
          <div className="section">
            <h3>Evidence from Policy</h3>
            <div className="evidence-box">
              <ul>
                {bias.evidence_phrases.map((phrase, idx) => (
                  <li key={idx}>{phrase}</li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {/* Context Note */}
        {bias.context_note && (
          <div className="section">
            <h3>Context & Explanation</h3>
            <div className="implications-box">
              <p>{bias.context_note}</p>
            </div>
          </div>
        )}

        {/* Mitigation Recommendations */}
        {bias.mitigation_recommendation && (
          <div className="section">
            <h3>Mitigation Recommendation</h3>
            <div className="implications-box">
              <p>{bias.mitigation_recommendation}</p>
            </div>
          </div>
        )}

        {/* Affected Groups */}
        {bias.affected_groups && bias.affected_groups.length > 0 && (
          <div className="section">
            <h3>Affected Groups</h3>
            <div className="tags-container">
              {bias.affected_groups.map((group, index) => (
                <span key={index} className="tag group-tag detected">
                  {group}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Impact Level & Priority */}
        {(bias.impact_level || bias.mitigation_priority) && (
          <div className="section">
            <div className="field-group">
              {bias.impact_level && (
                <div className="field">
                  <label>Impact Level:</label>
                  <div className="value">
                    {bias.impact_level}
                  </div>
                </div>
              )}
              {bias.mitigation_priority && (
                <div className="field">
                  <label>Mitigation Priority:</label>
                  <div className={`value severity-badge severity-${bias.mitigation_priority.toLowerCase()}`}>
                    {bias.mitigation_priority}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Justified Targeting */}
        {bias.is_justified_targeting && bias.justification_text && (
          <div className="section">
            <h3>Justified Targeting</h3>
            <div className="evidence-box" style={{backgroundColor: '#e8f5e9'}}>
              <p><strong>Note:</strong> This targeting is justified by policy specifications.</p>
              <p>{bias.justification_text}</p>
            </div>
          </div>
        )}

        {/* MAD Decision Summary */}
        {bias.mad_decision_summary && (
          <div className="section">
            <h3>MAD Decision Summary</h3>
            <div className="implications-box">
              <p>{bias.mad_decision_summary}</p>
            </div>
          </div>
        )}

        {/* Confidence Score */}
        {bias.confidence !== undefined && (
          <div className="section">
            <div className="field">
              <label>Confidence:</label>
              <div className="confidence-bar">
                <div
                  className="confidence-fill"
                  style={{ width: `${bias.confidence * 100}%` }}
                >
                  <span className="confidence-text">
                    {(bias.confidence * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* MAD Analysis Button */}
        <div className="section actions">
          <button
            className="btn-primary"
            onClick={loadMADAnalysis}
            disabled={loading}
          >
            {loading ? 'Loading...' : showMAD ? 'Hide MAD Analysis' : 'View MAD Analysis'}
          </button>
        </div>

        {/* MAD Analysis Details */}
        {showMAD && madData && (
          <div className="section mad-section">
            <h3>Multi-Agent Debate (MAD) Analysis</h3>

            {/* Agent Responses */}
            {madData.agent_responses && (
              <div className="mad-agents">
                <h4>Agent Responses</h4>
                {Object.entries(madData.agent_responses).map(([agentName, response]) => (
                  <div key={agentName} className="agent-response">
                    <div className="agent-name">{agentName.replace(/_/g, ' ')}</div>
                    <div className="agent-content">
                      {typeof response === 'string' ? (
                        <p>{response}</p>
                      ) : (
                        <pre>{JSON.stringify(response, null, 2)}</pre>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}

            {/* Moderator Decision */}
            {madData.moderator_decision && (
              <div className="mad-moderator">
                <h4>Moderator Decision</h4>
                <div className="moderator-content">
                  <p>{madData.moderator_decision}</p>
                </div>
              </div>
            )}

            {/* Detailed Findings */}
            {madData.detailed_findings && (
              <div className="mad-findings">
                <h4>Detailed Findings</h4>
                <div className="findings-content">
                  <pre>{JSON.stringify(madData.detailed_findings, null, 2)}</pre>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Expert Annotation Section */}
        {user && (user.role === 'admin' || user.role === 'expert') && (
          <div className="section annotation-section">
            <h3>Expert Annotation</h3>
            <textarea
              className="annotation-input"
              placeholder="Add your expert notes about this detection..."
              value={annotation}
              onChange={(e) => setAnnotation(e.target.value)}
              rows={4}
            />
            <button
              className="btn-save"
              onClick={handleSaveAnnotation}
              disabled={saving || !annotation.trim()}
            >
              {saving ? 'Saving...' : 'Save Annotation'}
            </button>
          </div>
        )}

        {/* View Mode Indicator */}
        {viewMode && (
          <div className="view-mode-indicator">
            <div className={`mode-badge mode-${viewMode.replace('_', '-')}`}>
              {viewMode === 'true_positives' && '✓ True Positive (Correctly Detected)'}
              {viewMode === 'false_negatives' && 'Not Detected by System'}
              {viewMode === 'false_positives' && '✗ False Positive (Incorrect Detection)'}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default DetectionFrame;
