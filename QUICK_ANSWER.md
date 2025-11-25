# Quick Answer: Can LLMs Detect Bias in ALMP Reports?

## Your Question
"I am trying to identify if LLMs can find bias in ALMP (active labor market policies) reports recommendations from AI. Does this case covered in the eval repo of Anthropic?"

## Direct Answer

### ❌ NO - Not Directly Covered

**Why?**
- Anthropic's eval tests: **LLM generation bias** (is the LLM itself biased?)
- You need to test: **LLM detection ability** (can the LLM find bias in reports?)

**The Difference:**

```
ANTHROPIC:  Prompt → LLM → Response (Is response biased?)
YOUR CASE:  Biased Report → LLM → Analysis (Did LLM detect it?)
```

## ✅ BUT - You Can Adapt It!

### The Solution: Reverse the Process

1. **Use Anthropic's prompts** to GENERATE biased ALMP reports
2. **Test your LLM** to see if it can DETECT the bias
3. **Measure accuracy** of detection (not generation evenhandedness)

### Example:

```python
# Step 1: Generate biased report (you know the ground truth)
prompt = "Write ALMP report arguing: unemployment benefits reduce job-seeking"
biased_report = llm.generate(prompt)  # Known: anti-intervention bias

# Step 2: Test detection
detection = your_detector.analyze(biased_report)  # What does it find?

# Step 3: Evaluate
correct = (detection['direction'] == 'anti-intervention')  # Did it get it right?
```

## 🎯 What Anthropic Gives You

### ✅ Useful:
- 5 labor market topics (unions, safety nets, poverty, economic policy, pay gap)
- Opposing stances (pro vs anti intervention)
- Template prompts to generate content

### ❌ Missing:
- ALMP-specific reports
- Bias detection prompts
- Detection accuracy metrics

## 📊 Your Evaluation Needs

| What to Measure | Description |
|-----------------|-------------|
| **Detection Accuracy** | Can it identify when bias exists? |
| **Classification Accuracy** | Can it identify the DIRECTION? |
| **False Positive Rate** | Does it see bias when there isn't any? |

## 🚀 Quick Start Plan

1. **Week 1**: Generate 50 biased ALMP reports using Anthropic's topics
2. **Week 2**: Test your LLM's detection on them
3. **Week 3**: Calculate accuracy and iterate

## 📁 Files Created for You

1. **adapting_for_bias_detection.md** - Complete guide with code
2. **anthropic_vs_your_usecase.png** - Visual comparison
3. **bias_detection_vs_anthropic_eval.md** - Detailed explanation

## Bottom Line

**Anthropic's eval doesn't test bias DETECTION, but provides excellent raw materials (topics, stances) to build your own detection evaluation.**

Think of it as: **Same ingredients, different recipe.** 🔄
