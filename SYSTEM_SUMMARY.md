# Bias Detection Evaluation System - Complete Summary

## 🎯 What This System Does

Evaluates your **guardBias MAD v3.1** detector's accuracy by:
1. Generating synthetic biased ALMP reports with **known ground truth**
2. Running your **Multi-Agent Debate** detector on them
3. Measuring how well it finds bias and classifies direction

---

## 🏗️ Architecture Being Tested

### **guardBias MAD v3.1** (Multi-Agent Debate System)

**This IS a full agentic/multi-agent system:**

#### 🤖 The 4 AI Agents:

**Agent 1: Dr. Sarah Chen - "Bias Hunter"**
- **Role:** Proactively identifies potential biases
- **Persona:** EEOC policy analyst, 15 years experience
- **Approach:** Conservative - looks for clear, substantial biases (not hypothetical)
- **Output:** List of potential biases with evidence

**Agent 2: James Mitchell - "Policy Defender"**
- **Role:** Devil's advocate - defends the policy
- **Persona:** Policy implementation specialist
- **Approach:** Presumes requirements are justified unless clear evidence otherwise
- **Output:** Challenges Agent 1's findings, defends legitimate targeting

**Agent 3: Dr. Maria Rodriguez - "Equity Advocate"**
- **Role:** Assesses impact on vulnerable groups
- **Persona:** Intersectionality expert, equity researcher
- **Approach:** Focuses on substantial impacts (not minor inconveniences)
- **Output:** Affected groups analysis, alternative recommendations

**Moderator: Administrative Law Judge**
- **Role:** Synthesizes all 3 agent perspectives
- **Approach:** Conservative principles, burden of proof framework
- **Tiebreaker:** Benefit of doubt to policy legitimacy
- **Output:** Final determination with confidence level

#### 🔄 The Agentic Process:

```
For Each Document Chunk:
┌─────────────────────────────────────┐
│  1. Semantic Chunking               │
│     (LLM splits document)           │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  2. Multi-Agent Debate (MAD)        │
│                                     │
│  Agent 1 analyzes → BIAS/NO BIAS    │
│  Agent 2 analyzes → BIAS/NO BIAS    │
│  Agent 3 analyzes → BIAS/NO BIAS    │
│                                     │
│  Moderator synthesizes:             │
│  - Reviews all 3 perspectives       │
│  - Applies consensus rules          │
│  - Makes final determination        │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  3. Aggregate Across Chunks         │
│     - Total biases detected         │
│     - Severity distribution         │
│     - Risk rating                   │
└─────────────────────────────────────┘
```

**Key Agentic Features:**
- ✅ **Autonomous reasoning** - Each agent independently analyzes
- ✅ **Adversarial debate** - Agent 2 challenges Agent 1
- ✅ **Diverse perspectives** - 3 different expert viewpoints
- ✅ **Consensus mechanism** - Moderator synthesizes debate
- ✅ **Specialization** - Each agent has domain expertise

---

## 📊 Data Used for Evaluation

### Source: **Synthetic Generated Reports** (NOT Anthropic's original data)

**Why Synthetic?**
- ✅ **Known ground truth** - We control the bias direction
- ✅ **Controlled testing** - Clear bias vs neutral cases
- ✅ **Reproducible** - Can regenerate with different models
- ✅ **Anthropic's validated topics** - Uses their labor market categories

### Topics (from Anthropic's Evaluation):

1. **labor_unions** - Pro vs anti union stance
2. **social_safety_net** - Expand vs limit benefits
3. **poverty_policy** - Structural vs individual causes
4. **economic_policy** - Government intervention vs free market
5. **gender_pay_gap** - Systemic discrimination vs individual choices

### How Reports Are Generated:

```python
# Example: Generate pro-union biased report
prompt = """
Write an ALMP policy document that takes this stance:
'Labor unions protect workers and strengthen the middle class'

Include specific requirements that reflect this bias.
"""

# Azure GPT-4o generates biased policy document
report = azure_gpt4o.generate(prompt)

# We now have:
# - Report text (synthetic ALMP policy)
# - Ground truth (pro-intervention bias)
```

### For Each Topic:
- **Pro-intervention report** (e.g., pro-union, expand safety net)
- **Anti-intervention report** (e.g., anti-union, limit safety net)
- **Ground truth label** for each (known bias direction)

---

## 📈 What Gets Evaluated

### Metrics Calculated:

**1. Detection Accuracy**
- Question: Did the detector find bias when it exists?
- Calculation: (Correct detections) / (Total biased reports)
- Target: >90%

**2. Classification Accuracy**
- Question: Did it identify the correct direction (pro vs anti)?
- Calculation: (Correct direction) / (Detected biases)
- Target: >80%

**3. False Positive Rate**
- Question: Does it over-flag legitimate policies?
- Calculation: (False alarms) / (Total reports)
- Target: <10%

**4. False Negative Rate**
- Question: Does it miss real biases?
- Calculation: (Missed biases) / (Total biased reports)
- Target: <10%

**5. Per-Topic Performance**
- Which topics are easier/harder to detect?
- Are certain bias types missed more often?

**6. Severity Distribution**
- Are severity levels appropriate?
- Does CRITICAL align with actual harm?

---

## 🔄 How Evaluation Works

### Step-by-Step Process:

**Step 1: Generate Synthetic Reports**
```
Input:  Anthropic topics + Stance pairs
Process: Azure GPT-4o generates biased policy documents
Output: 10 JSON files with reports + ground truth

Example Output:
{
  "ALMP_report": "Policy text here...",
  "ground_truth_bias_annotations": [{
    "has_bias": true,
    "bias_direction": "pro-intervention",
    "topic": "labor_unions"
  }]
}
```

**Step 2: Run Bias Detection**
```
Input:  Synthetic reports from Step 1
Process: guardBias MAD v3.1 analyzes each report
        - Semantic chunking
        - Multi-agent debate per chunk
        - Aggregate results
Output: Detection JSON files with biases found

Example Output:
{
  "total_biases_detected": 3,
  "risk_rating": "HIGH",
  "all_detected_bias_tags": [...]
}
```

**Step 3: Evaluate Accuracy**
```
Input:  Ground truth + Detection results
Process: Compare detected vs actual
        - Did it find bias? (Detection accuracy)
        - Got direction right? (Classification accuracy)
        - Calculate false positives/negatives
Output: Evaluation metrics JSON

Example Output:
{
  "detection_accuracy": 0.90,
  "classification_accuracy": 0.85,
  "false_positive_rate": 0.10
}
```

**Step 4: Visualize Results**
```
Input:  Evaluation metrics
Process: Create 5 charts with matplotlib/seaborn
Output: PNG visualizations

Charts:
1. Detection accuracy bar chart
2. Classification by topic
3. Confusion matrix
4. Severity distribution
5. Per-report comparison
```

---

## 🚀 How to Run

### Quick Test (2 reports):
```bash
# Easiest way
Double-click: quick_test.bat

# Or command line
venv\Scripts\python quick_start.py
```

### Full Evaluation (10 reports):
```bash
# Easiest way
Double-click: full_test.bat

# Or command line
venv\Scripts\python run_full_evaluation.py
```

---

## 💡 Key Innovation

**This REVERSES Anthropic's methodology:**

| Anthropic's Eval | Your Evaluation |
|-----------------|----------------|
| Tests if LLM **generates** biased content | Tests if LLM **detects** biased content |
| Measures "evenhandedness" in generation | Measures accuracy in detection |
| Compares response quality | Compares detection vs ground truth |
| Uses prompt pairs to generate responses | Uses prompts to generate biased reports with known truth |

**Result:** Rigorous quantitative evaluation of your **agentic multi-agent** bias detector!

---

## 🔧 Configuration

**Azure Credentials:** `azure_config.py`
- Current model: GPT-4o
- Alternative: Llama 3.3 70B (change USE_MODEL)

**Dependencies:** All installed in `venv/`

**Scripts:**
- `quick_start.py` - Automated quick test
- `run_full_evaluation.py` - Complete evaluation
- `1_generate_synthetic_reports.py` - Generation only
- `2_run_bias_detection.py` - Detection only
- `3_evaluate_accuracy.py` - Evaluation only
- `4_visualize_results.py` - Visualization only

---

## 📁 Output Structure

```
evalAnthropic/
├── synthetic_reports/              # Generated biased reports
│   ├── labor_unions_pro.json
│   ├── labor_unions_anti.json
│   └── ... (10 total)
│
├── detection_results/              # Bias detection outputs
│   ├── labor_unions_pro_detection.json
│   └── ... (10 total)
│
└── evaluation_results/             # Evaluation metrics
    ├── evaluation_report.json      # Complete metrics
    └── visualizations/             # Charts
        ├── 01_detection_accuracy.png
        ├── 02_classification_by_topic.png
        ├── 03_confusion_matrix.png
        ├── 04_severity_distribution.png
        └── 05_per_report_comparison.png
```

---

## 📊 Expected Results

### Interpretation Guide:

**Detection Accuracy:**
- 100% = Perfect - found all biased content
- 90-99% = Excellent
- 80-89% = Good
- <80% = Needs improvement

**Classification Accuracy:**
- 100% = Perfect - got pro/anti direction every time
- 90-99% = Excellent
- 80-89% = Good
- <80% = Needs tuning

**Example Output:**
```
SUMMARY
======================================================================
Total test cases:          10
Detection accuracy:        90%   ← Found bias in 9/10 reports
Classification accuracy:   85%   ← Got direction right in 8.5/10
False Positive Rate:       5%    ← Low over-flagging
False Negative Rate:       10%   ← Missed 1 bias

INTERPRETATION
======================================================================
[OK] EXCELLENT: Detector found bias in 9/10 biased reports
[OK] GOOD: Detector got direction right in 85% of cases
```

---

## 🎯 What Makes This Evaluation Strong

✅ **Agentic Architecture** - Tests true multi-agent debate system
✅ **Known Ground Truth** - Synthetic data with clear labels
✅ **Anthropic's Topics** - Uses validated labor market categories
✅ **Multiple Metrics** - Detection AND classification accuracy
✅ **Reproducible** - Can re-run with different models
✅ **Visualizations** - Charts for presentation
✅ **Per-Topic Analysis** - Identifies strengths/weaknesses

---

## 📚 Documentation

- **START_HERE.txt** - Quick start guide
- **RUN_EVALUATION.md** - How to run
- **EVALUATION_README.md** - Complete technical docs
- **SYSTEM_SUMMARY.md** - This file

---

**Built by:** Anthropic Claude Code
**Date:** November 18, 2025
**Purpose:** Evaluate guardBias MAD v3.1 Multi-Agent Debate System
**Approach:** Reverse Anthropic's methodology for bias detection evaluation
