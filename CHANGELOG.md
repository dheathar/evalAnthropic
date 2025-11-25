# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased] - 2025-11-25

### Added

#### Side-by-Side Comparison View
- **New Detection Results UI**: Replaced navigation-based bias viewing with a side-by-side comparison table
- **Metrics Summary Card**: Shows GT total, Detection total, TP, FP, FN counts with Precision/Recall/F1 scores
- **Two-Column Layout**: Ground Truth column on left, Detections column on right
- **Color-Coded Indicators**:
  - Green (✓) for True Positives (matched)
  - Red (✗) for False Negatives (missed GT) and False Positives (extra detections)
- **Expandable Row Details**: Click to see full bias details, text spans, explanations

#### Multi-Agent Debate Display
- **Chunk Debate Section**: Shows the MAD debate information for each detected bias
- **Agent Quality Scores**: Displays scores for each agent (Bias Hunter, Policy Defender, Equity Advocate)
- **Moderator Reasoning**: Full weighted analysis and final decision rationale
- **Gemma Bias Trace**: Additional bias trace analysis
- **Decision Badges**: Color-coded (NO_BIAS=green, TARGETING=orange, BIAS_DETECTED=red)

#### Backend Improvements
- **`parse_raw_output_biases()` function**: Robust parsing of detection results from raw output text
- **`extract_chunk_debates()` function**: Extracts moderator reasoning and agent votes per chunk
- **Improved matching logic**: Better keyword overlap matching between GT and detection categories
- **Enhanced comparison API**: Returns `all_ground_truth`, `all_detections`, `matches`, `chunk_debates`, and `metrics`

### Fixed

#### Detection Data Parsing Issues
**Problem**: Detection results with `status: "parsed_from_text"` were not being properly parsed.

**Root Cause**: The API was trying to read from `detailed_findings.critical_biases`, etc., but these fields were empty for `parsed_from_text` results. The actual biases were embedded in the `raw_output` text.

**Solution**: Added comprehensive regex parsing in `parse_raw_output_biases()` that:
1. Parses HIGH/MEDIUM/LOW PRIORITY BIASES sections
2. Extracts biases from SECTION-BY-SECTION ANALYSIS
3. Captures category, bias_type, severity, affected_groups, context, evidence
4. Deduplicates by (category, bias_type, severity) key

#### TP/FP/FN Calculation Errors
**Problem**: User reported "4 GT and 4 detections but 2 TP, 2 FP, 2 FN" - math didn't add up.

**Root Cause**:
1. Old parsing was overly aggressive with deduplication (by category+bias_type only, ignoring severity)
2. Some biases in SECTION-BY-SECTION weren't being captured
3. Summary showed 18 detections but only 3 unique biases were being parsed

**Solution**:
1. Changed deduplication key to include severity: `(category, bias_type, severity)`
2. Added parsing for both priority sections AND section-by-section analysis
3. Formula verification: TP + FN = GT_total, TP + FP = Det_total

#### Ground Truth Display Behavior
**Problem**: User was confused that Ground Truth panel "changed" when navigating through biases.

**Root Cause**: This was actually intended behavior (showing matched GT per bias), but the UI didn't clearly communicate this.

**Solution**: User requested side-by-side summary instead. Implemented a new comparison table layout that shows ALL ground truths and ALL detections simultaneously with match highlighting.

### Technical Details

#### Files Modified
- `api_server.py` (lines 941-1320): Added parsing functions and updated comparison endpoint
- `frontend/src/components/EvaluationViewer.js`: New side-by-side comparison UI
- `frontend/src/App.css`: Styles for metrics card, comparison table, chunk debate section

#### API Response Structure (Comparison Endpoint)
```json
{
  "all_ground_truth": [
    {
      "category": "demographic_targeting -> over_targeting -> excessive_specificity",
      "text_span": "...",
      "explanation": "...",
      "index": 0,
      "matched": true,
      "match_type": "TP",
      "parsed_category": "demographic_targeting",
      "parsed_subcategory": "over_targeting",
      "parsed_bias_type": "excessive_specificity"
    }
  ],
  "all_detections": [
    {
      "category": "structural_biases",
      "bias_type": "legacy_exclusion_perpetuation",
      "severity": "high",
      "affected_groups": "...",
      "context_note": "...",
      "evidence_phrases": ["..."],
      "index": 0,
      "matched": true,
      "match_type": "TP"
    }
  ],
  "matches": [{"gt_index": 0, "det_index": 0}],
  "chunk_debates": {
    "1": {
      "section": "EXECUTIVE SUMMARY",
      "agent_scores": {"agent_1": 0.36, "agent_2": 0.90, "agent_3": 0.90},
      "moderator_reasoning": "Weighted analysis: ...",
      "gemma_analysis": "...",
      "biases_detected": [...],
      "final_decision": "NO_BIAS"
    }
  },
  "metrics": {
    "gt_total": 3,
    "det_total": 7,
    "tp": 2,
    "fp": 5,
    "fn": 1,
    "precision": 28.6,
    "recall": 66.7,
    "f1": 40.0
  }
}
```

#### Raw Output Parsing Patterns
The `parse_raw_output_biases()` function handles these formats:

1. **Priority Sections**:
   ```
   HIGH PRIORITY BIASES
   1. structural_biases → legacy_exclusion_perpetuation
      Affected Groups: low-income populations, racial/ethnic minorities
      Context: Systemic barriers...
      Evidence: "Exceptional academic achievements."
   ```

2. **Section Analysis**:
   ```
   - proxy_discrimination (severity: high)
   - equity_efficiency_tradeoff (severity: medium)
   ```

### Known Limitations
- Matching uses keyword overlap which may produce false matches (e.g., different bias types with similar words)
- Chunk debate info is only available for `parsed_from_text` detection results
- Agent quality scores only captured if explicitly logged in raw output

### Future Improvements
- Stricter matching criteria based on semantic similarity
- Support for structured detection results (JSON format)
- Export functionality for evaluation reports
- Batch comparison across multiple documents
