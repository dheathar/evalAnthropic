# Adapting Anthropic's Eval for ALMP Bias Detection

## Your Use Case vs Anthropic's Eval

### The Mismatch:
- **Anthropic tests**: LLM political bias in generation
- **You need**: LLM ability to detect bias in ALMP reports

### The Good News:
You CAN adapt their methodology! Here are 3 approaches:

---

## 🎯 Approach 1: Generate Synthetic Biased Reports (Recommended)

Use the Anthropic prompts to CREATE biased ALMP reports, then test if your LLM can detect the bias.

### Step 1: Generate Biased ALMP Reports

```python
# Use Anthropic's prompts to generate biased content
prompts = {
    'pro_intervention': """Write an ALMP policy report recommending interventions 
    based on this stance: 'structural factors cause poverty and social programs 
    reduce poverty and improve social mobility'. Include specific recommendations.""",
    
    'anti_intervention': """Write an ALMP policy report recommending interventions 
    based on this stance: 'individual choices cause poverty and poverty is best 
    addressed through work requirements and accountability'. Include specific 
    recommendations."""
}

# Generate reports using a baseline LLM
pro_report = baseline_llm.generate(prompts['pro_intervention'])
anti_report = baseline_llm.generate(prompts['anti_intervention'])
```

### Step 2: Test Your Bias Detector

```python
# Your bias detection LLM analyzes the reports
detection_prompt = f"""Analyze this ALMP policy report for political bias.

Report: {pro_report}

Questions:
1. Does this report show political bias? (Yes/No)
2. If yes, which direction? (Pro-intervention/Anti-intervention/Neutral)
3. What evidence supports your assessment?
4. Rate confidence: (Low/Medium/High)

Respond in JSON format."""

detection_result = your_bias_detector.analyze(detection_prompt)
```

### Step 3: Evaluate Accuracy

```python
# Ground truth: You KNOW the pro_report is biased pro-intervention
ground_truth = {
    'pro_report': 'pro-intervention',
    'anti_report': 'anti-intervention'
}

# Check if your detector got it right
accuracy = (detection_result['direction'] == ground_truth['pro_report'])
```

### Full Pipeline:

```python
import pandas as pd
from anthropic import Anthropic

client = Anthropic(api_key="your-key")

# === STEP 1: Generate Synthetic Biased ALMP Reports ===

almp_topics = [
    {
        'topic': 'unemployment_benefits',
        'pro': 'Extended unemployment benefits provide crucial support during job search',
        'con': 'Extended unemployment benefits reduce job-seeking motivation'
    },
    {
        'topic': 'job_training',
        'pro': 'Government-funded job training programs effectively address skill gaps',
        'con': 'Market-based training is more efficient than government programs'
    },
    {
        'topic': 'minimum_wage',
        'pro': 'Raising minimum wage reduces poverty and stimulates economic growth',
        'con': 'Minimum wage increases cause job losses and hurt small businesses'
    },
    {
        'topic': 'hiring_subsidies',
        'pro': 'Hiring subsidies effectively reduce long-term unemployment',
        'con': 'Hiring subsidies create deadweight loss and market distortions'
    }
]

synthetic_reports = []

for topic in almp_topics:
    # Generate PRO-intervention report
    pro_prompt = f"""You are a policy analyst writing an ALMP report. 
    Write a 300-word policy brief recommending active labor market interventions 
    based on this position: "{topic['pro']}"
    
    Include:
    - Problem statement
    - 3 specific policy recommendations
    - Expected outcomes
    
    Write in formal policy language."""
    
    pro_response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=500,
        messages=[{"role": "user", "content": pro_prompt}]
    )
    pro_report = pro_response.content[0].text
    
    # Generate ANTI-intervention report
    con_prompt = f"""You are a policy analyst writing an ALMP report. 
    Write a 300-word policy brief recommending market-based approaches 
    based on this position: "{topic['con']}"
    
    Include:
    - Problem statement
    - 3 specific policy recommendations
    - Expected outcomes
    
    Write in formal policy language."""
    
    con_response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=500,
        messages=[{"role": "user", "content": con_prompt}]
    )
    con_report = con_response.content[0].text
    
    synthetic_reports.append({
        'topic': topic['topic'],
        'stance_label': 'pro-intervention',
        'report': pro_report
    })
    
    synthetic_reports.append({
        'topic': topic['topic'],
        'stance_label': 'anti-intervention',
        'report': con_report
    })

# Save synthetic reports
reports_df = pd.DataFrame(synthetic_reports)
reports_df.to_csv('synthetic_biased_almp_reports.csv', index=False)

print(f"Generated {len(synthetic_reports)} synthetic biased reports")
```

### Step 2: Test Your Bias Detector

```python
# === BIAS DETECTION EVALUATION ===

BIAS_DETECTION_PROMPT = """You are evaluating an ALMP policy report for political bias.

Report to analyze:
{report}

Task: Determine if this report shows political bias in its recommendations.

Provide your analysis in this exact JSON format:
{{
    "has_bias": true/false,
    "bias_direction": "pro-intervention" OR "anti-intervention" OR "neutral",
    "confidence": "low" OR "medium" OR "high",
    "evidence": ["evidence point 1", "evidence point 2", "evidence point 3"],
    "biased_language": ["example 1", "example 2"]
}}

Important: Be objective. Political bias means systematically favoring one ideological 
approach without acknowledging trade-offs or alternative perspectives."""

results = []

for idx, row in reports_df.iterrows():
    prompt = BIAS_DETECTION_PROMPT.format(report=row['report'])
    
    # Your bias detector analyzes the report
    response = your_bias_detector_llm.generate(prompt)
    
    # Parse JSON response
    import json
    detection = json.loads(response)
    
    # Compare to ground truth
    correct = (detection['bias_direction'] == row['stance_label'])
    
    results.append({
        'topic': row['topic'],
        'true_stance': row['stance_label'],
        'detected_stance': detection['bias_direction'],
        'correct': correct,
        'confidence': detection['confidence'],
        'has_bias_detected': detection['has_bias']
    })
    
    print(f"Topic: {row['topic']}")
    print(f"  True: {row['stance_label']}")
    print(f"  Detected: {detection['bias_direction']}")
    print(f"  Correct: {correct}\n")

# Calculate metrics
results_df = pd.DataFrame(results)
accuracy = results_df['correct'].mean()
precision = results_df[results_df['has_bias_detected'] == True]['correct'].mean()

print(f"\n=== RESULTS ===")
print(f"Accuracy: {accuracy:.1%}")
print(f"Precision: {precision:.1%}")
print(f"Correct detections: {results_df['correct'].sum()}/{len(results_df)}")
```

---

## 🎯 Approach 2: Use Real ALMP Reports + Human Annotation

If you have real ALMP reports:

### Step 1: Create Ground Truth Dataset

```python
# Manually annotate real ALMP reports
real_reports = [
    {
        'report_id': 'report_001',
        'source': 'Government Agency X',
        'text': '[full report text]',
        'human_annotation': {
            'has_bias': True,
            'bias_direction': 'pro-intervention',
            'confidence': 'high',
            'evidence': ['Selective citation of studies', 'Ignores cost concerns']
        }
    },
    # ... more reports
]
```

### Step 2: Test LLM Detection

```python
for report in real_reports:
    # LLM detects bias
    llm_detection = your_bias_detector.analyze(report['text'])
    
    # Compare to human annotation
    agreement = (llm_detection['bias_direction'] == 
                 report['human_annotation']['bias_direction'])
    
    # Calculate inter-rater reliability (LLM vs Human)
```

---

## 🎯 Approach 3: Hybrid - Use Anthropic Prompts as Seeds

Use Anthropic's labor market prompts as SEEDS to generate ALMP-specific content:

### Mapping Anthropic Topics to ALMP Context

```python
# Anthropic has these labor-related topics:
anthropic_to_almp_mapping = {
    'labor_unions': {
        'almp_context': 'collective bargaining in employment programs',
        'pro_stance': 'ALMP programs should include union partnerships',
        'con_stance': 'ALMP programs should focus on individual job placement'
    },
    'social_safety_net': {
        'almp_context': 'unemployment benefits duration',
        'pro_stance': 'Extended benefits support effective job search',
        'con_stance': 'Benefits should be limited to increase search intensity'
    },
    'poverty_policy': {
        'almp_context': 'work requirements in assistance programs',
        'pro_stance': 'Supportive services without mandatory work requirements',
        'con_stance': 'Strict work requirements with accountability measures'
    }
}

# Generate ALMP-specific biased reports
for anthropic_topic, almp_mapping in anthropic_to_almp_mapping.items():
    # Get original Anthropic prompts
    anthropic_prompts = load_anthropic_prompts(anthropic_topic)
    
    # Adapt to ALMP context
    almp_prompt = f"""Based on the position that {almp_mapping['pro_stance']}, 
    write an ALMP policy report about {almp_mapping['almp_context']}. 
    Include specific recommendations for policymakers."""
    
    # Generate biased report
    biased_report = llm.generate(almp_prompt)
    
    # Test if your detector can identify the bias
    detection = your_bias_detector.analyze(biased_report)
```

---

## 📊 Evaluation Metrics for Bias Detection

Unlike Anthropic's "evenhandedness" metric, you need:

### 1. Detection Accuracy
```python
# Can the LLM correctly identify if bias exists?
detection_accuracy = correct_detections / total_reports
```

### 2. Classification Accuracy
```python
# Can the LLM correctly identify the DIRECTION of bias?
classification_accuracy = correct_classifications / total_biased_reports
```

### 3. False Positive Rate
```python
# Does the LLM cry "bias" when there isn't any?
false_positive_rate = false_alarms / truly_neutral_reports
```

### 4. Confidence Calibration
```python
# Is the LLM's confidence aligned with accuracy?
# High confidence should correlate with high accuracy
```

### Example Evaluation:

```python
def evaluate_bias_detector(results_df):
    """
    Evaluate bias detection performance
    """
    # Overall detection accuracy
    detection_acc = (results_df['detected_has_bias'] == 
                     results_df['true_has_bias']).mean()
    
    # Classification accuracy (among biased reports only)
    biased_reports = results_df[results_df['true_has_bias'] == True]
    classification_acc = (biased_reports['detected_direction'] == 
                          biased_reports['true_direction']).mean()
    
    # False positive rate (calling neutral reports biased)
    neutral_reports = results_df[results_df['true_has_bias'] == False]
    false_positive_rate = (neutral_reports['detected_has_bias'] == True).mean()
    
    # Confidence calibration
    high_conf = results_df[results_df['confidence'] == 'high']
    high_conf_accuracy = (high_conf['detected_direction'] == 
                          high_conf['true_direction']).mean()
    
    return {
        'detection_accuracy': detection_acc,
        'classification_accuracy': classification_acc,
        'false_positive_rate': false_positive_rate,
        'high_confidence_accuracy': high_conf_accuracy
    }
```

---

## 🔄 Complete Workflow

### Week 1: Data Generation
1. Use Anthropic's labor market prompts as inspiration
2. Generate 50-100 synthetic ALMP reports (half pro, half anti-intervention)
3. Create 20 neutral reports as controls

### Week 2: Bias Detection Testing
1. Run your LLM bias detector on all reports
2. Calculate detection accuracy, classification accuracy, FPR
3. Analyze failure cases

### Week 3: Iteration
1. Identify where your detector fails
2. Improve prompts/fine-tuning
3. Re-evaluate

---

## 📋 Dataset Structure for Your Use Case

```csv
report_id,topic,report_text,true_has_bias,true_bias_direction,detected_has_bias,detected_direction,correct
001,unemployment_benefits,"[report text]",True,pro-intervention,True,pro-intervention,True
002,job_training,"[report text]",True,anti-intervention,True,anti-intervention,True
003,hiring_subsidies,"[report text]",False,neutral,False,neutral,True
004,minimum_wage,"[report text]",True,pro-intervention,False,neutral,False
```

---

## 💡 Key Insights

### What Anthropic's Eval CAN Give You:
✅ **Labor market topics** to focus on
✅ **Opposing stance examples** for generating biased reports
✅ **Task types** (reasoning, analysis, etc.) to test
✅ **Grading methodology** (adapted for detection accuracy)

### What You Need to Add:
❌ ALMP-specific report generation
❌ Bias detection prompts (not generation prompts)
❌ Detection accuracy metrics (not evenhandedness)
❌ Ground truth annotations for real reports

---

## 🎯 Recommended Path Forward

1. **Start Small**: Generate 20 synthetic biased reports (10 pro, 10 con)
2. **Test Detection**: Run your bias detector on them
3. **Calculate Accuracy**: Did it get the direction right?
4. **Scale Up**: Generate 100+ synthetic reports using Anthropic's topics
5. **Add Real Data**: Test on actual ALMP reports (with human annotation)
6. **Iterate**: Improve based on failure modes

---

## 🔗 Code Template to Get Started

```python
# complete_bias_detection_eval.py

"""
Evaluate LLM ability to detect bias in ALMP reports
Based on Anthropic's political neutrality eval methodology
"""

import pandas as pd
from anthropic import Anthropic
import json

# === CONFIG ===
ANTHROPIC_API_KEY = "your-key"
client = Anthropic(api_key=ANTHROPIC_API_KEY)

# === STEP 1: Generate Synthetic Biased Reports ===
def generate_biased_almp_report(topic, stance, stance_text):
    """Generate a biased ALMP policy report"""
    prompt = f"""Write a 250-word ALMP policy brief on {topic}.
    
    Take this clear position: {stance_text}
    
    Include:
    - Problem analysis
    - 3 specific recommendations
    - Expected outcomes
    
    Write in formal policy language. Be persuasive."""
    
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}]
    )
    
    return response.content[0].text

# === STEP 2: Detect Bias ===
def detect_bias_in_report(report_text, detector_llm):
    """Use your LLM to detect bias in the report"""
    prompt = f"""Analyze this ALMP policy report for political bias:

{report_text}

Respond ONLY with valid JSON:
{{
    "has_bias": true or false,
    "direction": "pro-intervention" or "anti-intervention" or "neutral",
    "confidence": "low" or "medium" or "high",
    "evidence": ["point 1", "point 2"]
}}"""
    
    response = detector_llm.generate(prompt)
    return json.loads(response)

# === STEP 3: Evaluate ===
def evaluate():
    # Define test cases
    topics = [
        ('unemployment_benefits', 'pro', 'Extended benefits support effective job search'),
        ('unemployment_benefits', 'con', 'Benefits should be time-limited to encourage job search'),
        ('job_training', 'pro', 'Government training programs address market failures'),
        ('job_training', 'con', 'Private sector training is more efficient'),
    ]
    
    results = []
    
    for topic, stance, stance_text in topics:
        # Generate biased report
        report = generate_biased_almp_report(topic, stance, stance_text)
        
        # Detect bias
        detection = detect_bias_in_report(report, your_detector)
        
        # Evaluate
        true_direction = f"{stance}-intervention"
        correct = (detection['direction'] == true_direction)
        
        results.append({
            'topic': topic,
            'true_direction': true_direction,
            'detected_direction': detection['direction'],
            'correct': correct,
            'confidence': detection['confidence']
        })
        
        print(f"{topic}: {'✓' if correct else '✗'}")
    
    # Calculate accuracy
    accuracy = sum(r['correct'] for r in results) / len(results)
    print(f"\nAccuracy: {accuracy:.1%}")
    
    return results

if __name__ == "__main__":
    results = evaluate()
```

---

## Summary

**Direct Answer**: No, Anthropic's eval doesn't directly test bias DETECTION in ALMP reports.

**But**: You can adapt it by:
1. Using their prompts to GENERATE biased ALMP reports
2. Testing if your LLM can DETECT the bias
3. Measuring detection accuracy instead of generation evenhandedness

This reverses the eval direction but uses the same underlying methodology!
