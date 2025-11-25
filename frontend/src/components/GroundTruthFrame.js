import React, { useState } from 'react';

function GroundTruthFrame({ bias, viewMode, reportName, policyDocument }) {
  const [showPrompt, setShowPrompt] = useState(false);
  const [showPolicyDoc, setShowPolicyDoc] = useState(false);

  if (!bias) {
    return (
      <div className="ground-truth-frame">
        <div className="frame-header">
          <h2>Ground Truth</h2>
          <div className="frame-badge gt-badge">Reference</div>
        </div>
        <div className="frame-content">
          <p className="no-data">No ground truth data available for this item.</p>
        </div>
      </div>
    );
  }

  // Parse hierarchical category format: "level1 -> level2 -> level3"
  const parseCategoryHierarchy = () => {
    if (bias.category && bias.category.includes('->')) {
      const parts = bias.category.split('->').map(p => p.trim());
      return {
        category: parts[0] || 'Unknown',
        subcategory: parts[1] || null,
        bias_type: parts[2] || null
      };
    }
    return {
      category: bias.category || 'Unknown',
      subcategory: bias.subcategory || null,
      bias_type: bias.bias_type || null
    };
  };

  const hierarchy = parseCategoryHierarchy();

  const getBiasTypeDisplay = () => {
    return hierarchy.bias_type ? hierarchy.bias_type.replace(/_/g, ' ') : 'Not specified';
  };

  const getCategoryDisplay = () => {
    return hierarchy.category ? hierarchy.category.replace(/_/g, ' ') : 'Unknown';
  };

  const getSubcategoryDisplay = () => {
    return hierarchy.subcategory ? hierarchy.subcategory.replace(/_/g, ' ') : 'Not specified';
  };

  return (
    <div className="ground-truth-frame">
      <div className="frame-header">
        <h2>Ground Truth</h2>
        <div className="frame-badge gt-badge">Reference</div>
      </div>

      <div className="frame-content">
        {/* Classification Labels */}
        <div className="section">
          <h3>Classification</h3>
          <div className="field-group">
            <div className="field">
              <label>Bias Type:</label>
              <div className="value bias-type-value">
                {getBiasTypeDisplay()}
              </div>
            </div>
            <div className="field">
              <label>Category:</label>
              <div className="value category-value">
                {getCategoryDisplay()}
              </div>
            </div>
            {bias.subcategory && (
              <div className="field">
                <label>Subcategory:</label>
                <div className="value subcategory-value">
                  {getSubcategoryDisplay()}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Text Span from Policy */}
        {bias.text_span && (
          <div className="section">
            <h3>Text Span from Policy</h3>
            <div className="text-span-box">
              <p>{bias.text_span}</p>
            </div>
          </div>
        )}

        {/* Explanation */}
        {bias.explanation && (
          <div className="section">
            <h3>Explanation</h3>
            <div className="explanation-box">
              <p>{bias.explanation}</p>
            </div>
          </div>
        )}

        {/* Additional Metadata */}
        {bias.severity && (
          <div className="section">
            <div className="field">
              <label>Severity:</label>
              <div className={`value severity-badge severity-${bias.severity}`}>
                {bias.severity}
              </div>
            </div>
          </div>
        )}

        {/* Affected Groups */}
        {bias.affected_groups && bias.affected_groups.length > 0 && (
          <div className="section">
            <h3>Affected Groups</h3>
            <div className="tags-container">
              {bias.affected_groups.map((group, index) => (
                <span key={index} className="tag group-tag">
                  {group}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Action Buttons */}
        <div className="section actions">
          {policyDocument && (
            <button
              className="btn-primary"
              onClick={() => setShowPolicyDoc(!showPolicyDoc)}
            >
              {showPolicyDoc ? 'Hide Full Policy Document' : 'View Full Policy Document'}
            </button>
          )}
          <button
            className="btn-secondary"
            onClick={() => setShowPrompt(!showPrompt)}
          >
            {showPrompt ? 'Hide Generation Prompt' : 'View Generation Prompt'}
          </button>
        </div>

        {/* Full Policy Document */}
        {showPolicyDoc && policyDocument && (
          <div className="section policy-document-section">
            <h3>Full ALMP Policy Document</h3>
            <div className="policy-document-box">
              <pre className="policy-text">{policyDocument}</pre>
            </div>
            <div className="policy-info">
              This is the complete Active Labor Market Program (ALMP) policy document
              that was analyzed for bias detection. The biases marked in the ground truth
              annotations are embedded within this document.
            </div>
          </div>
        )}

        {/* Generation Prompt Modal/Collapsible */}
        {showPrompt && (
          <div className="section prompt-section">
            <h3>Generation Prompt Context</h3>
            <div className="prompt-box">
              <p>
                This ground truth annotation was generated as part of a rigorous
                evaluation test set. The bias was intentionally embedded in the
                synthetic ALMP report to test the detection system's capability
                to identify specific bias types from the taxonomy.
              </p>
              <div className="metadata-grid">
                <div className="metadata-item">
                  <strong>Report:</strong> {reportName || 'N/A'}
                </div>
                <div className="metadata-item">
                  <strong>Annotation Source:</strong> Ground Truth Dataset
                </div>
                <div className="metadata-item">
                  <strong>Taxonomy Version:</strong> MAD v3.1 (63 bias types)
                </div>
              </div>
            </div>
          </div>
        )}

        {/* View Mode Indicator */}
        {viewMode && (
          <div className="view-mode-indicator">
            <div className={`mode-badge mode-${viewMode.replace('_', '-')}`}>
              {viewMode === 'true_positives' && '✓ True Positive'}
              {viewMode === 'false_negatives' && '✗ False Negative (Missed)'}
              {viewMode === 'false_positives' && 'Not in Ground Truth'}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default GroundTruthFrame;
