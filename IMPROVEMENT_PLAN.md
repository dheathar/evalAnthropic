# Bias Detection System Improvement Plan

**Version**: 1.0
**Date**: 2025-12-27
**Current System**: guardBias MAD v3.1 (F1: 41.9%)
**Target**: Production-ready bias detection system (F1: >75%)

---

## Executive Summary

This plan addresses the critical performance gaps in the current bias detection system through a **5-dimensional improvement strategy**:

1. **Detection Performance** - Increase recall from 37.5% to >70%
2. **System Architecture** - Reduce 10-minute processing time to <2 minutes
3. **Evaluation Rigor** - Add human validation and real-world testing
4. **User Experience** - Complete GUI and add explainability features
5. **Production Readiness** - Add monitoring, testing, and deployment infrastructure

**Priority**: Focus first on **Detection Performance** (Phases 1-2) as current 37.5% recall makes the system unsuitable for any production use.

---

## Critical Issues Analysis

### 🔴 **Critical (Blocks Production Use)**

| Issue | Impact | Current | Target |
|-------|--------|---------|--------|
| **Low Recall** | Misses 62.5% of biases | 37.5% | >70% |
| **Catastrophic Failures** | 0% detection on some reports | 1/8 reports | 0/8 reports |
| **Timeout Rate** | 20% of reports fail | 2/10 reports | 0/10 reports |
| **Processing Time** | Too slow for batch analysis | 10 min/doc | <2 min/doc |

### 🟡 **Important (Limits Effectiveness)**

- **High False Positives**: 52.6% of detections are incorrect (10 FP / 19 total)
- **Taxonomy Granularity**: 12.2-point gap between category and type-level F1
- **Bias Type Blindness**: 100% miss rate on 3 bias types
- **Synthetic-Only Testing**: No real-world document validation

### 🟢 **Nice to Have (Future Enhancements)**

- Incomplete frontend features
- Limited visualization options
- No batch processing API
- No confidence calibration

---

## Improvement Strategy

## Phase 1: Fix Critical Detection Issues (2-3 weeks)

**Goal**: Increase recall from 37.5% to >60% and eliminate catastrophic failures

### 1.1 Implement Two-Stage Detection

**Problem**: Single-pass detection misses subtle biases
**Solution**: Add a dedicated "bias hunting" second pass

```python
# Current: Single MAD pass
result = run_mad_debate(document)

# Improved: Two-stage approach
stage1 = run_initial_detection(document)  # Broad scan
stage2 = run_targeted_search(document, missed_categories=identify_gaps(stage1))
result = merge_results(stage1, stage2)
```

**Expected Impact**: +15-20% recall
**Files to Modify**: `bias_detector_v3.1.py`

---

### 1.2 Add Bias-Specific Detection Prompts

**Problem**: 100% miss rate on `location_inaccessibility`, `traditional_sector_preference`, `urban_rural_imbalance`

**Solution**: Create specialized detection patterns for commonly missed biases

```yaml
# Add to agent prompts
specialized_patterns:
  location_inaccessibility:
    triggers:
      - "services located in [city/region]"
      - "must attend in person at"
      - "accessible via [limited transportation]"
    questions:
      - "Who cannot easily reach these locations?"
      - "What about rural/remote residents?"

  traditional_sector_preference:
    triggers:
      - "manufacturing jobs"
      - "traditional industries"
      - "exclude gig economy/freelance"
    questions:
      - "Are emerging sectors (tech, gig) mentioned?"
      - "Is this steering people to legacy industries?"
```

**Expected Impact**: +10-15% recall on these specific types
**Files to Create**: `config/specialized_detection_patterns.yaml`
**Files to Modify**: `bias_detector_v3.1.py` (add pattern matching)

---

### 1.3 Implement Hierarchical Detection

**Problem**: 12.2-point F1 gap between category and type detection
**Solution**: Detect broad category first, then narrow to specific type

```python
# Current: Try to identify specific type immediately
detected_type = agent.identify_bias_type(chunk)  # Often wrong

# Improved: Hierarchical approach
category = agent.identify_category(chunk)  # Easier task
if category == "program_design":
    subcategory = agent.identify_subcategory(chunk, category)  # Narrower
    specific_type = agent.identify_type(chunk, subcategory)  # Most specific
```

**Expected Impact**: +8-12% type-level accuracy
**Files to Modify**: `bias_detector_v3.1.py` (refactor agent logic)

---

### 1.4 Add Fallback Detection for Zero-Bias Cases

**Problem**: `economic_policy_anti_intervention` returned 0 detections (should have 3)
**Solution**: Implement safety net for suspiciously clean documents

```python
def detect_with_fallback(document):
    result = run_mad_debate(document)

    if result['total_biases_detected'] == 0:
        # Trigger high-sensitivity re-scan
        result_fallback = run_mad_debate(
            document,
            sensitivity='high',
            require_justification_for_no_bias=True
        )
        return result_fallback

    return result
```

**Expected Impact**: Eliminate 0-detection failures
**Files to Modify**: `bias_detector_v3.1.py`

---

## Phase 2: Reduce False Positives & Improve Accuracy (2-3 weeks)

**Goal**: Increase precision from 47.4% to >70%

### 2.1 Implement Confidence Scoring

**Problem**: No way to filter low-confidence detections
**Solution**: Add multi-factor confidence scores

```python
def calculate_confidence(detection):
    factors = {
        'agent_consensus': 0.3,    # 3/3 agents agree = high
        'evidence_strength': 0.25, # Multiple text spans = high
        'severity_alignment': 0.20, # Severity matches harm = high
        'pattern_match': 0.15,     # Matches known pattern = high
        'context_support': 0.10    # Document context confirms = high
    }

    confidence = sum(
        weight * score_factor(detection, factor)
        for factor, weight in factors.items()
    )

    return confidence  # 0.0 - 1.0

# Filter low-confidence detections
final_results = [d for d in detections if d['confidence'] > 0.6]
```

**Expected Impact**: Reduce FP by 40-50%
**Files to Modify**: `bias_detector_v3.1.py`

---

### 2.2 Add Bias Type Confusion Matrix Training

**Problem**: Detector confuses similar bias types (e.g., `proxy_discrimination` over-detected)
**Solution**: Learn from misclassifications

```python
# Analyze evaluation results to find confusion patterns
confusion_analysis = {
    'proxy_discrimination': {
        'over_detected': 2,  # FP count
        'commonly_confused_with': ['arbitrary_thresholds', 'bureaucratic_barriers'],
        'distinguishing_features': {
            'proxy_discrimination': 'indirectly excludes protected group',
            'arbitrary_thresholds': 'no clear justification for cutoff',
            'bureaucratic_barriers': 'process complexity, not indirect exclusion'
        }
    }
}

# Add to agent prompts
agent_prompt += f"""
IMPORTANT: '{bias_type}' is commonly confused with {confused_types}.
Key distinction: {distinguishing_features[bias_type]}
"""
```

**Expected Impact**: +10-15% precision
**Files to Create**: `analysis/confusion_matrix_analysis.py`
**Files to Modify**: Agent prompts in `config/almp_bias_taxonomy.yaml`

---

### 2.3 Implement Contextual Validation

**Problem**: Detections don't account for document context (e.g., intentional targeting vs bias)
**Solution**: Add context-aware validation step

```python
def validate_detection_in_context(detection, full_document):
    """Check if apparent bias is actually justified targeting"""

    # Check for explicit justification
    justification_keywords = [
        "specifically targets", "focus on", "prioritizes",
        "evidence shows", "data indicates", "research demonstrates"
    ]

    # Look for justification near detected bias
    context_window = get_surrounding_text(detection['text_span'], window=500)
    has_justification = any(kw in context_window for kw in justification_keywords)

    # Adjust confidence based on context
    if has_justification:
        detection['confidence'] *= 0.7  # Reduce confidence
        detection['notes'].append('May be justified targeting - review context')

    return detection
```

**Expected Impact**: Reduce FP by 20-30% on legitimate targeting
**Files to Modify**: `bias_detector_v3.1.py`

---

## Phase 3: Performance & Scalability (1-2 weeks)

**Goal**: Reduce processing time from 10 min to <2 min per document

### 3.1 Parallelize Agent Execution

**Problem**: Agents run sequentially
**Solution**: Run all 3 agents in parallel

```python
# Current: Sequential execution (slow)
agent1_result = agent1.analyze(chunk)
agent2_result = agent2.analyze(chunk)
agent3_result = agent3.analyze(chunk)
moderator_result = moderator.synthesize([agent1, agent2, agent3])

# Improved: Parallel execution
import concurrent.futures

def analyze_chunk_parallel(chunk):
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(agent1.analyze, chunk),
            executor.submit(agent2.analyze, chunk),
            executor.submit(agent3.analyze, chunk)
        ]
        agent_results = [f.result() for f in futures]

    moderator_result = moderator.synthesize(agent_results)
    return moderator_result
```

**Expected Impact**: 3x speedup on agent analysis (8-10 min → 3-4 min)
**Files to Modify**: `bias_detector_v3.1.py`

---

### 3.2 Implement Smart Chunking

**Problem**: Fixed chunking processes entire document even if no bias detected
**Solution**: Adaptive chunking with early stopping

```python
def smart_chunking(document):
    """Process document adaptively based on bias density"""

    # Quick scan first
    quick_scan_result = run_fast_scan(document[:2000])  # First 2k chars

    if quick_scan_result['bias_density'] < 0.1:
        # Low bias density - use larger chunks
        chunks = create_chunks(document, size=1500)
    else:
        # High bias density - use smaller chunks for precision
        chunks = create_chunks(document, size=800)

    return chunks

def process_with_early_stopping(chunks):
    """Stop processing if no biases found in initial sections"""
    results = []
    no_bias_streak = 0

    for chunk in chunks:
        result = analyze_chunk(chunk)
        results.append(result)

        if result['biases_found'] == 0:
            no_bias_streak += 1
            if no_bias_streak >= 3:  # 3 clean chunks in a row
                # Run verification on remaining document
                remaining = ''.join(chunks[len(results):])
                final_check = run_fast_scan(remaining)
                if final_check['likely_bias_free']:
                    break  # Early stop
        else:
            no_bias_streak = 0

    return results
```

**Expected Impact**: 30-50% speedup on clean documents
**Files to Modify**: `bias_detector_v3.1.py`

---

### 3.3 Add Response Caching

**Problem**: Re-analyzing same document chunks wastes API calls
**Solution**: Cache embeddings and responses

```python
import hashlib
from functools import lru_cache

class CachedDetector:
    def __init__(self):
        self.cache = {}

    def get_cache_key(self, text, agent_config):
        """Create deterministic cache key"""
        content = f"{text}|{json.dumps(agent_config, sort_keys=True)}"
        return hashlib.sha256(content.encode()).hexdigest()

    @lru_cache(maxsize=1000)
    def analyze_chunk_cached(self, text, agent_config_hash):
        """Cached analysis to avoid re-processing same content"""
        cache_key = self.get_cache_key(text, agent_config_hash)

        if cache_key in self.cache:
            return self.cache[cache_key]

        result = self.analyze_chunk(text)
        self.cache[cache_key] = result
        return result
```

**Expected Impact**: 60-80% cost reduction on repeated analysis
**Files to Modify**: `bias_detector_v3.1.py`

---

## Phase 4: Evaluation & Validation (2-3 weeks)

**Goal**: Build confidence in system with rigorous validation

### 4.1 Human-in-the-Loop Validation

**Problem**: No human validation of current results
**Solution**: Manual review of false positives and false negatives

**Tasks**:
1. Recruit 3 domain experts (labor market policy analysts)
2. Have them review all 15 false negatives: "Is this actually a bias?"
3. Have them review all 10 false positives: "Is this a false alarm?"
4. Calculate inter-rater agreement (Krippendorff's alpha)
5. Update ground truth based on consensus

**Expected Impact**: Corrected ground truth, better understanding of errors
**Files to Create**: `validation/human_annotation_guide.md`, `validation/annotation_results.json`

---

### 4.2 Real-World Document Testing

**Problem**: Only tested on synthetic GPT-4o generated documents
**Solution**: Test on actual ALMP policy documents

**Tasks**:
1. Collect 20 real ALMP policy documents from:
   - US Department of Labor
   - EU Employment Programs
   - State/local job training programs
2. Have domain experts annotate for biases
3. Run detector on real documents
4. Compare performance: synthetic vs real-world

**Expected Impact**: Understand real-world performance gap
**Files to Create**: `real_world_test_cases/`, `REAL_WORLD_EVALUATION.md`

---

### 4.3 Cross-Model Validation

**Problem**: Only tested GPT-4o, planned Llama evaluation incomplete
**Solution**: Test with multiple LLMs

**Models to Test**:
- ✅ GPT-4o (current baseline: 41.9% F1)
- 🔄 Claude Sonnet 3.5 (Anthropic)
- 🔄 Llama 3.3 70B (Meta)
- 🔄 GPT-4 Turbo (OpenAI)
- 🔄 Gemini 1.5 Pro (Google)

**Expected Impact**: Identify best-performing model, understand model-specific biases
**Files to Create**: `run_session_claude.py`, `run_session_gemini.py`, `CROSS_MODEL_COMPARISON.md`

---

### 4.4 Adversarial Testing

**Problem**: No testing of edge cases or adversarial inputs
**Solution**: Create challenging test cases

**Test Categories**:
1. **Subtle Bias**: Bias expressed through implication, not explicit language
2. **Context-Dependent**: Bias only apparent with full document context
3. **Justified Targeting**: Legitimate targeting that looks like bias
4. **Ambiguous Cases**: Debatable whether bias exists
5. **No Bias**: Truly neutral documents to test false positive rate

**Expected Impact**: Identify system weaknesses, improve robustness
**Files to Create**: `adversarial_test_cases/`, `ADVERSARIAL_TESTING_REPORT.md`

---

## Phase 5: User Experience & Production (2-3 weeks)

**Goal**: Make system usable and production-ready

### 5.1 Complete React Frontend

**Current State**: Components exist but need refinement
**Remaining Work**:

1. ✅ Login component (`frontend/src/components/Login.js`)
2. ✅ Evaluations list (`frontend/src/components/EvaluationsList.js`)
3. ✅ Evaluation viewer (`frontend/src/components/EvaluationViewer.js`)
4. ✅ Ground truth frame (`frontend/src/components/GroundTruthFrame.js`)
5. ✅ Detection frame (`frontend/src/components/DetectionFrame.js`)
6. 🚧 **TODO**: CSS styling (create polished UI)
7. 🚧 **TODO**: Integration testing (ensure all components work together)
8. 🚧 **TODO**: Deployment guide (how to deploy to production)

**Expected Impact**: Usable GUI for evaluation and annotation
**Files to Modify**: `frontend/src/styles/*.css`, `frontend/README.md`

---

### 5.2 Add Explainability Features

**Problem**: Users don't understand WHY bias was detected
**Solution**: Add rich explanations

**Features to Add**:
1. **Agent Reasoning Display**: Show each agent's full reasoning
2. **Evidence Highlighting**: Highlight exact text spans that triggered detection
3. **Confidence Breakdown**: Show contribution of each confidence factor
4. **Similar Examples**: "This is similar to bias pattern X in training data"
5. **Counterfactual**: "If we changed [X] to [Y], bias would be eliminated"

**Expected Impact**: Increased trust, easier debugging
**Files to Modify**: `bias_detector_v3.1.py` (add explainability data), frontend components

---

### 5.3 Implement Batch Processing API

**Problem**: Can only process one document at a time
**Solution**: Add batch API endpoint

```python
# api_server.py

@app.route('/api/batch_detect', methods=['POST'])
def batch_detect_bias():
    """Process multiple documents in parallel"""
    documents = request.json['documents']  # List of documents

    # Process in parallel
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as executor:
        futures = {
            executor.submit(detect_bias, doc): doc['id']
            for doc in documents
        }

        results = {}
        for future in concurrent.futures.as_completed(futures):
            doc_id = futures[future]
            results[doc_id] = future.result()

    return jsonify(results)
```

**Expected Impact**: Enable batch processing of policy databases
**Files to Modify**: `api_server.py`

---

### 5.4 Add Monitoring & Observability

**Problem**: No visibility into system performance in production
**Solution**: Add comprehensive monitoring

**Metrics to Track**:
- Detection latency (p50, p95, p99)
- API costs per document
- Agent consensus rate
- Confidence score distribution
- Error rates and types
- Cache hit rate

**Tools to Use**:
- Prometheus for metrics
- Grafana for dashboards
- Sentry for error tracking

**Expected Impact**: Operational visibility
**Files to Create**: `monitoring/metrics.py`, `monitoring/dashboards.json`

---

## Phase 6: Advanced Features (Future)

### 6.1 Active Learning Pipeline

**Concept**: Use human feedback to continuously improve

```python
# When user corrects a detection
@app.route('/api/correction', methods=['POST'])
def record_correction():
    correction = request.json
    # Store: {detected_bias, actual_bias, document, explanation}

    # Periodically retrain on corrections
    if len(corrections) >= 100:
        fine_tune_agents(corrections)
```

---

### 6.2 Multi-Language Support

**Concept**: Detect bias in non-English ALMP documents
- Translate to English → Detect → Translate results back
- Or use multilingual models (mGPT, BLOOM)

---

### 6.3 Comparative Analysis

**Concept**: Compare multiple versions of same policy
- "Version 2 reduced `location_inaccessibility` by 60%"
- "New draft introduces `proxy_discrimination` not in original"

---

## Implementation Roadmap

### Quarter 1: Core Performance (Phases 1-2)
**Weeks 1-3**: Phase 1 (Detection fixes)
**Weeks 4-6**: Phase 2 (Accuracy improvements)
**Weeks 7-8**: Testing and validation

**Milestone**: 70% recall, 70% precision, 0% timeout rate

---

### Quarter 2: Production Readiness (Phases 3-5)
**Weeks 1-2**: Phase 3 (Performance optimization)
**Weeks 3-5**: Phase 4 (Real-world validation)
**Weeks 6-8**: Phase 5 (UX and production features)

**Milestone**: <2 min processing, complete GUI, production deployment

---

### Quarter 3: Advanced Features (Phase 6)
**Weeks 1-4**: Active learning pipeline
**Weeks 5-8**: Multi-language support
**Weeks 9-12**: Comparative analysis and advanced analytics

**Milestone**: Self-improving system with advanced capabilities

---

## Success Metrics

### Performance KPIs

| Metric | Current | Q1 Target | Q2 Target | Q3 Target |
|--------|---------|-----------|-----------|-----------|
| **Recall** | 37.5% | 70% | 75% | 80% |
| **Precision** | 47.4% | 70% | 75% | 80% |
| **F1 Score** | 41.9% | 70% | 75% | 80% |
| **Processing Time** | 10 min | 5 min | 2 min | 1 min |
| **Timeout Rate** | 20% | 5% | 0% | 0% |
| **Cost per Document** | ~$0.50 | ~$0.30 | ~$0.15 | ~$0.10 |

### Quality KPIs

| Metric | Q1 Target | Q2 Target | Q3 Target |
|--------|-----------|-----------|-----------|
| Human Agreement | 80% | 85% | 90% |
| Real-World F1 | - | 65% | 70% |
| User Satisfaction | - | 4.0/5.0 | 4.5/5.0 |

---

## Resource Requirements

### Development Team
- **1 ML Engineer**: Detection algorithm improvements
- **1 Backend Engineer**: API and infrastructure
- **1 Frontend Engineer**: GUI completion
- **0.5 DevOps Engineer**: Monitoring and deployment

### External Resources
- **3 Domain Experts**: 20 hours each for annotation
- **Computing**: $500/month for API costs (GPT-4o, Claude)
- **Infrastructure**: $200/month for hosting (AWS/GCP)

### Total Estimated Cost
- **Q1**: $40K (development) + $2K (infrastructure)
- **Q2**: $50K (development) + $3K (infrastructure)
- **Q3**: $40K (development) + $3K (infrastructure)

---

## Risk Assessment

### High Risk
🔴 **Detection improvements don't achieve 70% recall**
- Mitigation: Try ensemble of multiple models
- Mitigation: Switch to retrieval-augmented detection

🔴 **Real-world performance much worse than synthetic**
- Mitigation: Expand training set with real examples
- Mitigation: Fine-tune models on domain-specific data

### Medium Risk
🟡 **Timeout issues persist despite optimization**
- Mitigation: Implement progressive disclosure (analyze sections on-demand)
- Mitigation: Use faster model for initial scan, detailed model for flagged sections

🟡 **API costs exceed budget**
- Mitigation: Switch to open-source models (Llama, Mixtral)
- Mitigation: Implement more aggressive caching

### Low Risk
🟢 **Frontend completion takes longer than expected**
- Mitigation: Launch with basic UI first, enhance iteratively

---

## Decision Points

### After Phase 1 (Week 8)
**Decision**: Continue with current architecture OR redesign from scratch?
- **Continue if**: Recall >65% achieved
- **Redesign if**: Recall <60% despite all improvements

### After Phase 4 (Week 20)
**Decision**: Deploy to production OR continue testing?
- **Deploy if**: Real-world F1 >65%, human agreement >80%
- **Continue testing if**: Real-world F1 <60%

### After Q1 (Week 12)
**Decision**: Invest in Q2-Q3 OR pivot approach?
- **Invest if**: Core metrics met, positive user feedback
- **Pivot if**: Fundamental limitations discovered

---

## Next Steps

### Immediate Actions (This Week)

1. **Get Stakeholder Buy-In**
   - Review this plan with project stakeholders
   - Prioritize phases based on business needs
   - Allocate budget and resources

2. **Set Up Development Environment**
   - Create feature branches for each phase
   - Set up continuous integration
   - Prepare test harness for evaluation

3. **Begin Phase 1, Task 1.1**
   - Implement two-stage detection
   - Test on existing 8 reports
   - Measure recall improvement

### First Sprint (Weeks 1-2)

- ✅ Implement two-stage detection (1.1)
- ✅ Add specialized detection patterns (1.2)
- ✅ Implement hierarchical detection (1.3)
- ✅ Add fallback for zero-bias cases (1.4)
- ✅ Re-run evaluation on 8 existing reports
- ✅ Measure improvements vs baseline

**Success Criteria**: Recall >55% (from 37.5%), zero 0-detection failures

---

## Appendix: Alternative Approaches

### Alternative 1: Ensemble Multi-Model Detection

Instead of improving single MAD system, run multiple models in parallel:

```python
def ensemble_detection(document):
    results = [
        gpt4o_detector.detect(document),
        claude_detector.detect(document),
        llama_detector.detect(document)
    ]

    # Vote on final detections
    return majority_vote(results)
```

**Pros**: Higher accuracy through diversity
**Cons**: 3x cost, 3x latency

---

### Alternative 2: Retrieval-Augmented Detection

Instead of pure LLM reasoning, retrieve similar examples:

```python
def rag_detection(document):
    # Find similar biased documents
    similar_docs = vector_db.search(document, k=5)

    # Use as few-shot examples
    prompt = f"""
    Here are examples of biased policies:
    {format_examples(similar_docs)}

    Now analyze this policy:
    {document}
    """
    return llm.complete(prompt)
```

**Pros**: Learn from real examples, more grounded
**Cons**: Requires large annotated database

---

### Alternative 3: Fine-Tuned Specialist Model

Instead of general-purpose LLM, fine-tune on bias detection:

```python
# Fine-tune smaller model (Llama 7B) on bias detection task
training_data = [
    {"input": policy_text, "output": json.dumps(biases_found)},
    # ... 1000s of examples
]

fine_tuned_model = fine_tune(base_model="llama-7b", data=training_data)
```

**Pros**: Faster, cheaper, potentially more accurate
**Cons**: Requires large training dataset, less flexible

---

## Conclusion

This improvement plan provides a **structured path from 41.9% F1 to >75% F1** over 3 quarters. The critical focus for Quarter 1 is **fixing detection recall** through two-stage detection, specialized patterns, and hierarchical classification.

**Recommended First Action**: Implement Phase 1 (Detection Improvements) and measure impact before proceeding to subsequent phases.

**Go/No-Go Decision Point**: If Phase 1 doesn't achieve >60% recall, consider Alternative Approach #2 (Retrieval-Augmented Detection) or #3 (Fine-Tuned Model).

---

**Questions or Feedback?** Review this plan with your team and adjust priorities based on business requirements.
