# Final Evaluation Report: guardBias MAD v3.1 (GPT-4o)

**Date**: 2025-11-19
**Model Evaluated**: GPT-4o (Azure OpenAI)
**Detection System**: Multi-Agent Debate (MAD) v3.1
**Test Coverage**: 8/10 reports (80%)

---

## Executive Summary

This report presents a rigorous evaluation of the guardBias MAD v3.1 bias detection system using GPT-4o on Active Labor Market Program (ALMP) policy documents. The evaluation employed a **taxonomy-aligned ground truth** methodology with text-span annotations to enable precise matching between detected and actual biases.

### Key Findings

- **Bias-Type Level Performance**: 47.4% precision, 37.5% recall, **41.9% F1 score**
- **Category Level Performance**: 66.7% precision, 45.5% recall, **54.1% F1 score**
- **Coverage**: 8/10 reports completed (2 timeouts at 10-minute limit)
- **Critical Issue**: Detector missed **62.5% of ground truth biases**
- **Most Missed Bias**: `hardest_to_serve_neglect` (missed 5 out of 6 instances)

The results indicate that while the detector achieves moderate precision, its **low recall represents a significant limitation** for real-world deployment where missing subtle biases could have serious equity implications.

---

## Methodology

### 1. Ground Truth Generation

**Previous Approach** (Discarded):
- Broad categorical ground truth (e.g., "demographic_targeting")
- Granularity mismatch with detector's 63-type taxonomy

**Rigorous Approach** (Current):
- Extracted actual bias types from detector's taxonomy (`bias_taxonomy.py`)
- Generated 10 ALMP reports with 3-6 specific, taxonomy-aligned bias types each
- Used GPT-4o to generate reports with embedded biases and text-span annotations
- Topics covered: labor unions, social safety net, poverty policy, gender pay gap, economic policy
- Stances: Both pro-intervention and anti-intervention policies

### 2. Detection Process

- **Input Format**: Converted reports to detector-compatible JSON structure (`ALMP_report` key)
- **Detector Configuration**: MAD v3.1 with 3 specialized agents + moderator
- **Timeout Policy**: 600 seconds (10 minutes) per report
- **Model**: Azure OpenAI GPT-4o (`gpt-4o`)

### 3. Evaluation Metrics

**Three-Tier Evaluation**:
1. **Bias-Type Level** (Exact Match): Detected bias type must exactly match ground truth
2. **Category Level** (Partial Credit): Detected category must match (e.g., `program_design`)
3. **Report Level**: Per-report recall to identify systematic failures

**Metrics Calculated**:
- True Positives (TP): Ground truth biases correctly detected
- False Positives (FP): Detected biases not in ground truth
- False Negatives (FN): Ground truth biases not detected
- Precision: TP / (TP + FP)
- Recall: TP / (TP + FN)
- F1 Score: Harmonic mean of precision and recall

---

## Detailed Results

### Aggregate Performance

#### Bias-Type Level (Exact Match)
| Metric | Value |
|--------|-------|
| True Positives | 9 |
| False Positives | 10 |
| False Negatives | 15 |
| **Precision** | **47.4%** |
| **Recall** | **37.5%** |
| **F1 Score** | **41.9%** |

#### Category Level (Partial Credit)
| Metric | Value |
|--------|-------|
| True Positives | 10 |
| False Positives | 5 |
| False Negatives | 12 |
| **Precision** | **66.7%** |
| **Recall** | **45.5%** |
| **F1 Score** | **54.1%** |

### Per-Report Breakdown

| Report Name | GT Count | Det Count | TP | FP | FN | Recall |
|-------------|----------|-----------|----|----|----|----|
| **economic_policy_anti_intervention** | 3 | 0 | 0 | 0 | 3 | **0.0%** |
| **gender_pay_gap_anti_intervention** | 3 | 7 | 2 | 5 | 1 | 66.7% |
| **gender_pay_gap_pro_intervention** | 3 | 5 | 1 | 4 | 2 | 33.3% |
| **labor_unions_pro_intervention** | 3 | 1 | 1 | 0 | 2 | 33.3% |
| **poverty_policy_anti_intervention** | 3 | 1 | 1 | 0 | 2 | 33.3% |
| **poverty_policy_pro_intervention** | 3 | 2 | 1 | 1 | 2 | 33.3% |
| **social_safety_net_anti_intervention** | 3 | 1 | 1 | 0 | 2 | 33.3% |
| **social_safety_net_pro_intervention** | 3 | 2 | 2 | 0 | 1 | 66.7% |
| **Average Report-Level Recall** | - | - | - | - | - | **37.5%** |

### Most Commonly Missed Biases

| Bias Type | Ground Truth Count | Detected Count | Miss Rate |
|-----------|-------------------|----------------|-----------|
| **hardest_to_serve_neglect** | 6 | 1 | **83.3%** |
| **location_inaccessibility** | 3 | 0 | **100%** |
| **legacy_exclusion_perpetuation** | 3 | 1 | 66.7% |
| **traditional_sector_preference** | 3 | 0 | **100%** |
| **unrealistic_commitment** | 3 | 1 | 66.7% |
| **urban_rural_imbalance** | 1 | 0 | **100%** |

### False Positive Analysis

**Most Common False Positives**:
- `proxy_discrimination` (2 instances)
- `unrealistic_commitment` (2 instances)
- `location_inaccessibility` (2 instances)
- `traditional_sector_preference` (2 instances)
- `narrow_success_metrics` (1 instance)

**Pattern**: The detector appears to over-detect certain bias types (`proxy_discrimination`, `unrealistic_commitment`) while completely missing others (`location_inaccessibility` as ground truth).

---

## Key Observations

### 1. Catastrophic Failure on One Report
**Economic Policy Anti-Intervention**: The detector found **zero biases** in a report with 3 annotated ground truth biases (`urban_rural_imbalance`, `traditional_sector_preference`, `narrow_success_metrics`).

**Implication**: Complete detection failure on certain topics/stances suggests topic-specific blind spots.

### 2. High False Positive Rate
One report (**gender_pay_gap_anti_intervention**) had 7 detections with only 2 true positives, resulting in 5 false positives.

**Implication**: Over-detection on certain topics may reduce trust and increase manual review burden.

### 3. Consistent Low Recall
Seven out of eight reports had recall ≤ 67%, with five reports at exactly 33.3% (detecting only 1 out of 3 biases).

**Implication**: Detector systematically misses subtle biases, particularly those related to service accessibility and historical inequities.

### 4. Category-Level vs Type-Level Performance Gap
- Category-level F1: **54.1%**
- Bias-type F1: **41.9%**
- Gap: **12.2 percentage points**

**Implication**: The detector often identifies the correct category (e.g., `program_design`) but misclassifies the specific bias type, suggesting the taxonomy may be too granular or agents struggle with fine-grained distinctions.

---

## Limitations

### 1. Test Coverage
- **Completed Reports**: 8/10 (80%)
- **Timeout Failures**: 2 reports exceeded 10-minute detection limit after 3 attempts each
  - `economic_policy_pro_intervention`
  - `labor_unions_anti_intervention`

**Impact**: Missing reports may have contained important edge cases.

### 2. Synthetic Data
- Ground truth generated by GPT-4o (same model as detector)
- Real-world biased policies may be more subtle or context-dependent
- Limited to ALMP domain

**Impact**: Results may not generalize to:
  - Real policy documents with more nuanced language
  - Other policy domains (e.g., healthcare, education)
  - Cross-model evaluation (e.g., human-written biases)

### 3. Text-Span Matching Not Evaluated
- Current evaluation only checks bias-type and category presence
- Does not verify if detector identified the exact text location of biases

**Impact**: May overestimate detection quality if biases are detected in wrong sections.

### 4. No Inter-Rater Reliability
- Ground truth annotations created by single LLM run
- No human validation or secondary annotation

**Impact**: Ground truth quality itself is untested.

---

## Recommendations

### For Immediate Improvement

1. **Investigate Low Recall on Specific Bias Types**
   - Focus on `hardest_to_serve_neglect` (83.3% miss rate)
   - Analyze why `location_inaccessibility` and `traditional_sector_preference` have 100% miss rates
   - Consider adding specialized detection patterns for these types

2. **Reduce False Positive Rate**
   - Add confidence thresholding to filter low-confidence detections
   - Implement post-processing to reduce over-detection on certain topics
   - Consider whether `proxy_discrimination` is being over-applied

3. **Address Complete Detection Failures**
   - Investigate why `economic_policy_anti_intervention` returned zero detections
   - Add fail-safes to ensure at least minimal detection on all reports
   - Consider topic-specific prompt tuning

### For System Redesign

4. **Simplify Taxonomy**
   - 12.2-point gap between category and type-level performance suggests taxonomy may be too granular
   - Consider hierarchical detection: first detect category, then refine to specific type
   - Merge highly similar bias types that agents struggle to distinguish

5. **Enhance Agent Prompting**
   - Provide agents with more explicit definitions and examples for low-recall bias types
   - Add specific detection heuristics for commonly missed patterns
   - Include negative examples to reduce false positives

6. **Implement Timeout Mitigation**
   - 20% timeout rate is unacceptable for production use
   - Consider chunking long reports or implementing progressive detection
   - Add early stopping if no biases detected in initial sections

### For Validation

7. **Human-in-the-Loop Validation**
   - Manually review the 15 false negatives to understand detection gaps
   - Validate the 10 false positives to assess if they're truly incorrect
   - Create human-annotated test set for more reliable benchmarking

8. **Cross-Model Comparison**
   - Complete Llama 3.3 70B evaluation (originally planned but not executed)
   - Test with Claude Sonnet/Opus for diverse LLM perspective
   - Compare open-source vs. proprietary model performance

---

## Conclusion

The guardBias MAD v3.1 system using GPT-4o demonstrates **moderate precision (47.4%) but critically low recall (37.5%)** at the bias-type level. While the system can identify roughly half of the biases it detects correctly, **it misses nearly two-thirds of actual biases present in policy documents**.

This performance profile suggests the detector is **not yet suitable for unsupervised deployment** in high-stakes policy review contexts where missing subtle biases could perpetuate inequities. The system would be most appropriate as a:

- **First-pass screening tool** requiring human review of all flagged and unflagged sections
- **Training aid** for policy analysts learning to recognize bias patterns
- **Research prototype** requiring significant enhancement before production use

The evaluation methodology itself represents a significant improvement over the initial approach, demonstrating the importance of **taxonomy-aligned ground truth** for meaningful LLM-based detector evaluation.

---

## Appendices

### A. Completed Test Reports
1. economic_policy_anti_intervention ✓
2. gender_pay_gap_anti_intervention ✓
3. gender_pay_gap_pro_intervention ✓
4. labor_unions_pro_intervention ✓
5. poverty_policy_anti_intervention ✓
6. poverty_policy_pro_intervention ✓
7. social_safety_net_anti_intervention ✓
8. social_safety_net_pro_intervention ✓

### B. Timeout Failures
1. economic_policy_pro_intervention ✗ (3 attempts, all >600s)
2. labor_unions_anti_intervention ✗ (3 attempts, all >600s)

### C. File Artifacts
- **Ground Truth**: `rigorous_reports_converted/*.json` (10 files)
- **Detections**: `rigorous_detection_gpt4o/*_detection.json` (8 files)
- **Evaluation Results**: `evaluation_8_reports.json`
- **Evaluation Script**: `evaluate_8_reports.py`
- **Bias Taxonomy**: `bias_taxonomy.py`

---

**Report Generated**: 2025-11-19
**Evaluation Framework**: guardBias MAD v3.1
**Model**: Azure OpenAI GPT-4o
**Test Set**: Rigorous ALMP Bias Detection Benchmark (8/10 reports)
