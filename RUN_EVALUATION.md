# How to Run the Evaluation

## Quick Test (2 reports, ~5-10 minutes, ~$10-20)

```bash
cd C:\Users\panos\workspace\evalAnthropic
venv\Scripts\python quick_start.py
```

**This will automatically:**
1. Generate 2 synthetic biased reports (labor_unions topic)
2. Run bias detection on them
3. Evaluate accuracy and show results

**No prompts - fully automated!**

---

## Full Evaluation (10 reports, ~30 minutes, ~$35-70)

```bash
cd C:\Users\panos\workspace\evalAnthropic
venv\Scripts\python run_full_evaluation.py --skip-prompts
```

**This will:**
1. Generate 10 synthetic biased reports (5 topics × 2 stances each)
   - labor_unions (pro/anti)
   - social_safety_net (pro/anti)
   - poverty_policy (pro/anti)
   - economic_policy (pro/anti)
   - gender_pay_gap (pro/anti)
2. Run bias detection on all 10 reports
3. Evaluate detection accuracy vs. ground truth
4. Create 5 visualization charts

**Topics from Anthropic's labor market evaluation dataset**

---

## What You Get

### Metrics:
- **Detection Accuracy** - Did it find bias when present?
- **Classification Accuracy** - Did it get the direction right (pro vs anti)?
- **False Positive/Negative Rates**
- **Per-Topic Breakdown**
- **Severity Distribution**

### Output Files:

```
synthetic_reports/              # Generated biased reports
  labor_unions_pro_intervention.json
  labor_unions_anti_intervention.json
  ... (10 total)

detection_results/              # Bias detection outputs
  labor_unions_pro_intervention_detection.json
  ... (10 total)

evaluation_results/             # Evaluation metrics
  evaluation_report.json        # Complete metrics
  visualizations/               # Charts (PNG)
    01_detection_accuracy.png
    02_classification_by_topic.png
    03_confusion_matrix.png
    04_severity_distribution.png
    05_per_report_comparison.png
```

---

## Switching Between Models

You can use either GPT-4o or Llama 3.3 70B.

**To switch models:**

Edit `azure_config.py` and change line 14:

```python
# For GPT-4o (default, best quality)
USE_MODEL = "gpt-4o"

# For Llama 3.3 70B (open source, lower cost)
USE_MODEL = "llama-3.3-70b"
```

---

## Cost Breakdown

### Quick Test (2 reports):
- Generation: 2 reports × $0.50 = **$1-2**
- Detection: 2 reports × $5 = **$10-15**
- **Total: ~$11-17**

### Full Evaluation (10 reports):
- Generation: 10 reports × $0.50 = **$5-10**
- Detection: 10 reports × $5 = **$30-60**
- **Total: ~$35-70**

*Costs are approximate and depend on report length and Azure pricing*

---

## Understanding Results

### Detection Accuracy
**What it measures:** Can the detector find bias when it exists?

- **100%** = Perfect - found all biased content
- **90-99%** = Excellent
- **80-89%** = Good
- **<80%** = Needs improvement

### Classification Accuracy
**What it measures:** Can the detector identify the direction of bias?

- **100%** = Perfect - got pro vs anti correct every time
- **90-99%** = Excellent
- **80-89%** = Good
- **<80%** = Needs improvement

### Example Output:

```
SUMMARY
======================================================================
Total test cases:          10
Detection accuracy:        90%
Classification accuracy:   85%

INTERPRETATION
======================================================================
[OK] EXCELLENT: Detector found bias in 9/10 biased reports
[OK] GOOD: Detector got direction right in 85% of cases
```

---

## Troubleshooting

### "No module named 'X'"
```bash
venv\Scripts\pip install -r requirements.txt
```

### "AZURE_OPENAI_API_KEY not found"
Check that `azure_config.py` exists and has your credentials.

### Test takes too long
- Quick test should take 5-10 minutes
- Full evaluation should take 25-35 minutes
- If longer, check Azure API rate limits

### Detection fails with timeout
Increase timeout in script or use fewer reports for testing.

---

## Next Steps After Evaluation

1. **Analyze Results**
   - Check `evaluation_results/evaluation_report.json` for detailed metrics
   - Review visualizations in `evaluation_results/visualizations/`

2. **Identify Patterns**
   - Which topics are harder to detect?
   - Are certain bias types missed?
   - Is direction classification accurate?

3. **Tune Your Detector**
   - Adjust agent prompts in `bias_detector_v3.1.py`
   - Modify severity thresholds
   - Update taxonomy if needed

4. **Expand Testing**
   - Generate more reports per topic for robust testing
   - Test on real ALMP policy documents
   - Compare v2.1 vs v3.1 detection modes

---

## Questions?

See `EVALUATION_README.md` for complete documentation.
