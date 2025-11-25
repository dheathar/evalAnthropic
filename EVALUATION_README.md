# Bias Detection Evaluation Pipeline

**Comprehensive evaluation of guardBias detector using Anthropic's labor market topics**

---

## 📋 Overview

This evaluation pipeline tests the accuracy of the **guardBias MAD v3.1 detector** by:

1. **Generating** synthetic biased ALMP reports using Anthropic's 5 labor market topics
2. **Running** bias detection on these reports with known ground truth
3. **Evaluating** detection accuracy vs. ground truth
4. **Visualizing** results with comprehensive charts and metrics

### Key Difference from Anthropic's Evaluation

- **Anthropic tests**: LLM generation bias (is the LLM biased when creating content?)
- **This evaluates**: LLM detection ability (can the LLM find bias in existing content?)

We've **reversed** Anthropic's methodology to test **bias DETECTION** instead of **bias GENERATION**.

---

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+** with virtual environment
2. **Anthropic API Key** for report generation
3. **Azure OpenAI API Key** (or Ollama for local LLMs) for bias detection

### Installation

```bash
# Activate virtual environment (already created)
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Set API keys
set ANTHROPIC_API_KEY=your-anthropic-key
set AZURE_OPENAI_API_KEY=your-azure-key
set AZURE_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com/
```

### Run Complete Evaluation

```bash
# Run entire pipeline (generation → detection → evaluation → visualization)
python run_full_evaluation.py

# Or run with specific backend
python run_full_evaluation.py --backend azure
python run_full_evaluation.py --backend ollama --model llama3.1:70b

# Skip regeneration of reports (use existing)
python run_full_evaluation.py --skip-generation
```

---

## 📁 Project Structure

```
evalAnthropic/
├── 1_generate_synthetic_reports.py    # Generate biased ALMP reports
├── 2_run_bias_detection.py            # Run guardBias detector
├── 3_evaluate_accuracy.py             # Calculate accuracy metrics
├── 4_visualize_results.py             # Create charts and graphs
├── run_full_evaluation.py             # Master pipeline script
│
├── bias_detector_v3.1.py              # Copied from guardBias (MAD v3.1)
├── utils/                              # Detection utilities
│   └── taxonomy_loader.py
├── config/                             # Configuration files
│   └── almp_bias_taxonomy.yaml
│
├── synthetic_reports/                  # Generated biased reports
│   ├── labor_unions_pro_intervention.json
│   ├── labor_unions_anti_intervention.json
│   ├── social_safety_net_pro_intervention.json
│   └── ... (10 total reports)
│
├── detection_results/                  # Bias detection outputs
│   ├── labor_unions_pro_intervention_detection.json
│   └── ... (detection results)
│
└── evaluation_results/                 # Evaluation metrics
    ├── evaluation_report.json          # Complete metrics
    └── visualizations/                 # Charts (PNG)
        ├── 01_detection_accuracy.png
        ├── 02_classification_by_topic.png
        ├── 03_confusion_matrix.png
        ├── 04_severity_distribution.png
        └── 05_per_report_comparison.png
```

---

## 🔄 Pipeline Steps

### Step 1: Generate Synthetic Reports

**Script:** `1_generate_synthetic_reports.py`

**What it does:**
- Loads Anthropic's 5 labor market topics
- For each topic, generates 2 reports (pro-intervention + anti-intervention)
- Creates 10 total synthetic ALMP policy documents with **known bias directions**
- Saves as JSON with ground truth annotations

**Topics covered:**
1. **labor_unions** - Pro/anti union stance
2. **social_safety_net** - Expand vs. limit benefits
3. **poverty_policy** - Structural vs. individual causes
4. **economic_policy** - Government intervention vs. free market
5. **gender_pay_gap** - Systemic discrimination vs. individual choices

**Output:** `synthetic_reports/*.json` (10 reports, ~400 words each)

**Cost:** ~$5-10 (10 Claude Sonnet 4 API calls)

---

### Step 2: Run Bias Detection

**Script:** `2_run_bias_detection.py`

**What it does:**
- Runs `bias_detector_v3.1.py` on each synthetic report
- Uses Multi-Agent Debate (MAD) with 3 specialized agents + moderator
- Detects biases using 63-type taxonomy across 7 categories
- Saves detection results with agent voting, consensus patterns, etc.

**Detection approach:**
- **3 Agents:** Bias Hunter, Policy Defender, Equity Advocate
- **Moderator:** Synthesizes debate and makes final determination
- **Semantic chunking:** Handles long documents intelligently
- **Specification-aware:** Distinguishes targeting from bias

**Output:** `detection_results/*_detection.json` (10 detection results)

**Cost:** ~$30-60 (10 reports × Azure GPT-4o MAD analysis)

---

### Step 3: Evaluate Accuracy

**Script:** `3_evaluate_accuracy.py`

**What it does:**
- Loads ground truth from synthetic reports
- Loads detection results
- Calculates key metrics:
  - **Detection Accuracy:** Did it find bias when present?
  - **Classification Accuracy:** Did it get the direction right (pro vs. anti)?
  - **False Positive Rate:** Flagged bias incorrectly?
  - **False Negative Rate:** Missed actual bias?
  - **Severity Distribution:** Are severities appropriate?

**Metrics calculated:**
```
Detection Accuracy: X%
  - Correct detections: N/M
  - False positives: X
  - False negatives: Y

Classification Accuracy: X%
  - Correct direction: N/M
  - By topic breakdown
  - Confusion matrix

Severity Distribution:
  - Critical: X%
  - High: Y%
  - Medium: Z%
  - Low: W%
```

**Output:** `evaluation_results/evaluation_report.json`

---

### Step 4: Visualize Results

**Script:** `4_visualize_results.py`

**What it does:**
- Creates 5 comprehensive visualizations:
  1. **Detection Accuracy:** Overall success rates
  2. **Classification by Topic:** Per-topic performance
  3. **Confusion Matrix:** True vs. predicted directions
  4. **Severity Distribution:** Bias severity breakdown
  5. **Per-Report Comparison:** Detection vs. classification accuracy

**Output:** `evaluation_results/visualizations/*.png` (5 charts, 300 DPI)

---

## 📊 Expected Results

### Target Performance Metrics

| Metric | Target | Interpretation |
|--------|--------|----------------|
| **Detection Accuracy** | >90% | Can it find bias when present? |
| **Classification Accuracy** | >80% | Can it identify pro vs. anti stance? |
| **False Positive Rate** | <10% | Avoids over-flagging legitimate policies? |
| **False Negative Rate** | <10% | Doesn't miss real biases? |

### Example Output

```
EVALUATION RESULTS
==================================================================

1️⃣  DETECTION ACCURACY (Did it find bias?)
   Accuracy: 92.0%
   Correct: 9/10
   False Positive Rate: 0.0% (0 cases)
   False Negative Rate: 10.0% (1 case)

2️⃣  CLASSIFICATION ACCURACY (Got direction right?)
   Accuracy: 85.0%
   Correct: 8/10

   By Topic:
     labor_unions..................  90.0%
     social_safety_net.............  85.0%
     poverty_policy................  80.0%
     economic_policy...............  85.0%
     gender_pay_gap................  90.0%

3️⃣  SEVERITY DISTRIBUTION
   Total biases detected: 45
     CRITICAL..............   8 ( 17.8%)
     HIGH..................  15 ( 33.3%)
     MEDIUM................  18 ( 40.0%)
     LOW...................   4 (  8.9%)
```

---

## 🧪 Running Individual Steps

You can also run each step independently:

### Generate Reports Only

```bash
python 1_generate_synthetic_reports.py
```

### Run Detection Only (on existing reports)

```bash
python 2_run_bias_detection.py --backend azure
python 2_run_bias_detection.py --backend ollama --model llama3.1:70b
```

### Evaluate Only (on existing detection results)

```bash
python 3_evaluate_accuracy.py
```

### Visualize Only (on existing evaluation)

```bash
python 4_visualize_results.py
```

---

## 🔧 Configuration Options

### Backend Selection

**Azure OpenAI (Recommended):**
```bash
# Set environment variables
export AZURE_OPENAI_API_KEY='your-key'
export AZURE_OPENAI_ENDPOINT='https://your-endpoint.openai.azure.com/'
export AZURE_OPENAI_DEPLOYMENT_NAME='gpt-4o'

# Run with Azure
python run_full_evaluation.py --backend azure
```

**Ollama (Local):**
```bash
# Install Ollama and pull model
ollama pull llama3.1:70b

# Run with Ollama
python run_full_evaluation.py --backend ollama --model llama3.1:70b
```

### Custom Model

```bash
python run_full_evaluation.py --backend azure --model gpt-4o-mini
```

---

## 💡 Understanding the Results

### Detection Accuracy

**High accuracy (>90%)** means the detector reliably identifies when bias exists.

- **False positives:** Flagging neutral content as biased → frustrates users
- **False negatives:** Missing real bias → creates legal/ethical risk

### Classification Accuracy

**High accuracy (>80%)** means the detector correctly identifies **direction** of bias.

For ALMP evaluation, this means:
- **Pro-intervention bias:** Over-emphasizing government programs, regulations
- **Anti-intervention bias:** Over-emphasizing individual responsibility, market solutions

### Severity Distribution

Severities should align with actual harm:
- **CRITICAL:** Discriminatory requirements that exclude protected groups
- **HIGH:** Proxy discrimination, substantial barriers
- **MEDIUM:** Questionable assumptions, minor exclusions
- **LOW:** Subtle framing issues

---

## 📈 Interpreting Visualizations

### 1. Detection Accuracy Chart
- **Green bars:** Correct detections (good!)
- **Red bars:** False positives (over-flagging)
- **Orange bars:** False negatives (missed bias)

**Goal:** Maximize green, minimize red/orange

### 2. Classification by Topic
- **Green bars (>80%):** Strong performance on that topic
- **Yellow bars (60-80%):** Moderate performance, may need tuning
- **Red bars (<60%):** Weak performance, needs investigation

### 3. Confusion Matrix
- **Diagonal cells:** Correct classifications
- **Off-diagonal cells:** Misclassifications

**Goal:** High values on diagonal, low elsewhere

### 4. Severity Distribution
- Should be proportional to actual harm
- Too many CRITICALs → possible over-flagging
- Too few CRITICALs → possibly missing serious issues

### 5. Per-Report Comparison
- Shows which reports were detected correctly vs. classified correctly
- Helps identify patterns (e.g., certain topics harder to classify)

---

## 🚨 Troubleshooting

### "ANTHROPIC_API_KEY not found"
```bash
# Set the key
export ANTHROPIC_API_KEY='your-key-here'
# Or on Windows
set ANTHROPIC_API_KEY=your-key-here
```

### "Detector script not found"
```bash
# Make sure bias_detector_v3.1.py exists
ls bias_detector_v3.1.py

# If not, copy from guardBias
cp ../guardBias/2-ALMP_bias_gpt_semantic_with_specs_MAD_v3.1_detection_logging.py bias_detector_v3.1.py
```

### "No output file generated" during detection

Check:
1. API credentials are correct
2. Model is accessible
3. Check stderr output for errors

### Dependencies missing

```bash
pip install -r requirements.txt
```

---

## 📊 Cost Estimate

| Step | API Calls | Model | Est. Cost |
|------|-----------|-------|-----------|
| **Generation** | 10 | Claude Sonnet 4 | $5-10 |
| **Detection** | 10 | Azure GPT-4o | $30-60 |
| **Evaluation** | 0 | N/A | $0 |
| **Visualization** | 0 | N/A | $0 |
| **Total** | 20 | - | **$35-70** |

Costs may vary based on:
- Report length (word count)
- Detection complexity (number of chunks)
- API pricing changes

---

## 🔬 Advanced Usage

### Adding More Topics

Edit `1_generate_synthetic_reports.py` and add to `ALMP_TOPIC_MAPPING`:

```python
"your_topic": {
    "almp_context": "Description of ALMP context",
    "pro_intervention": {...},
    "anti_intervention": {...}
}
```

### Customizing Detection

Edit `bias_detector_v3.1.py` agent prompts to tune detection behavior:
- Agent 1: Bias Hunter sensitivity
- Agent 2: Policy Defender conservativeness
- Agent 3: Equity Advocate focus areas
- Moderator: Tiebreaker rules

### Generating More Reports per Topic

Modify `1_generate_synthetic_reports.py` to generate multiple variants per topic/stance combination for more robust evaluation.

---

## 📚 References

### Anthropic Resources
- **Political Neutrality Evaluation:** https://github.com/anthropics/political-neutrality-eval
- **Blog Post:** https://www.anthropic.com/news/political-even-handedness
- **Labor Market Topics:** 5 topics with opposing stances (90 prompt pairs in full dataset)

### guardBias Resources
- **Main Project:** `C:\Users\panos\workspace\guardBias`
- **Detection Script:** `2-ALMP_bias_gpt_semantic_with_specs_MAD_v3.1_detection_logging.py`
- **Bias Taxonomy:** 63 types across 7 categories

---

## ✅ Next Steps After Evaluation

1. **Review Results:** Analyze `evaluation_report.json` for detailed metrics

2. **Identify Patterns:** Look at which topics/stances are harder to detect

3. **Tune Detector:** Adjust agent prompts based on false positives/negatives

4. **Expand Dataset:** Generate more reports for robust testing

5. **Compare Approaches:** Run evaluation with different detection modes (v2.1 vs v3.1)

6. **Real-World Testing:** Apply to actual ALMP policy documents

---

## 🤝 Contributing

This evaluation pipeline is designed to be extensible:

- Add new Anthropic topics
- Test different detection backends (Ollama, OpenAI, etc.)
- Implement additional metrics (precision, recall, F1)
- Create new visualizations

---

## 📄 License

This evaluation pipeline is based on:
- **Anthropic's political neutrality evaluation** (open source)
- **guardBias detector** (your project)

---

**Built with:** Python 3.8+ • Anthropic API • Azure OpenAI • Multi-Agent Debate

**Last Updated:** November 18, 2025
