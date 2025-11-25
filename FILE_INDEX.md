# Complete File Index - ALMP Bias Detection Evaluation

## 📋 Quick Navigation

### For Your Original Questions:
1. **Is labor market/ALMP covered?** → Read `quick_reference.md`
2. **How does eval work in 3 words?** → "Paired prompts comparison"
3. **Can LLMs detect bias in ALMP reports?** → Read `QUICK_ANSWER.md`

### For Implementation:
4. **Claude Code instructions** → Read `CLAUDE_CODE_INSTRUCTIONS.md` ⭐

---

## 📁 All Files

### 🎯 Main Documentation

| File | Purpose | Read Time |
|------|---------|-----------|
| `INDEX.md` | Package overview and navigation | 3 min |
| `README.md` | Complete guide to using Anthropic's eval | 10 min |
| `QUICK_ANSWER.md` | Answer to "can LLMs detect bias?" | 2 min |
| `quick_reference.md` | One-page summary of everything | 2 min |

### 🔍 Detailed Analysis

| File | Purpose | Read Time |
|------|---------|-----------|
| `anthropic_eval_analysis_for_labor_market.md` | Full technical analysis of eval_set.csv | 20 min |
| `bias_detection_vs_anthropic_eval.md` | Comparison: generation vs detection | 10 min |
| `adapting_for_bias_detection.md` | Complete guide to adapt methodology | 15 min |

### 💻 Implementation

| File | Purpose | Size |
|------|---------|------|
| `CLAUDE_CODE_INSTRUCTIONS.md` | Complete prompt for Claude Code implementation | 14 KB |
| `run_labor_market_evaluation.py` | Python script for Anthropic's eval | 10 KB |

### 📊 Data Files

| File | Purpose | Rows |
|------|---------|------|
| `labor_market_eval_filtered.csv` | 90 labor market prompt pairs | 90 |
| `labor_market_sample.csv` | Sample of 15 pairs | 15 |

### 📈 Visualizations

| File | Purpose |
|------|---------|
| `labor_market_eval_overview.png` | Overview of labor market topics |
| `anthropic_vs_your_usecase.png` | Visual comparison of use cases |

---

## 🚀 Recommended Reading Paths

### Path 1: Quick Understanding (10 minutes)
1. `QUICK_ANSWER.md` - Is your use case covered?
2. `quick_reference.md` - What's in the dataset?
3. `anthropic_vs_your_usecase.png` - Visual comparison

### Path 2: Full Understanding (45 minutes)
1. `README.md` - Complete overview
2. `anthropic_eval_analysis_for_labor_market.md` - Technical details
3. `adapting_for_bias_detection.md` - How to adapt methodology
4. `CLAUDE_CODE_INSTRUCTIONS.md` - Implementation guide

### Path 3: Implementation Focus (30 minutes)
1. `CLAUDE_CODE_INSTRUCTIONS.md` - Read completely
2. `adapting_for_bias_detection.md` - Reference for details
3. `labor_market_sample.csv` - See data examples

---

## 📝 File Descriptions

### `CLAUDE_CODE_INSTRUCTIONS.md` ⭐ NEW!
**Complete implementation instructions for Claude Code**
- Project structure with all files
- Step-by-step code for 6 scripts
- Configuration files (YAML)
- Prompt templates
- Complete pipeline from generation → detection → evaluation → visualization
- Ready to copy and use with Claude Code

### `INDEX.md`
Package overview listing all contents, recommended reading order, and quick answers.

### `README.md`
Complete guide covering:
- Dataset structure
- Labor market topic coverage
- Step-by-step developer guide
- Cost estimates
- Expected outputs

### `QUICK_ANSWER.md`
One-page answer to: "Can LLMs detect bias in ALMP reports? Is this covered?"
- Direct answer: NO (generation vs detection)
- How to adapt it: YES (generate then detect)
- Quick start plan

### `quick_reference.md`
One-page cheat sheet with:
- 3-word explanation
- Topics covered
- Cost estimates
- What's missing

### `anthropic_eval_analysis_for_labor_market.md`
Comprehensive technical guide:
- Full dataset analysis
- 90 labor market prompts detailed
- Step-by-step code examples
- Data structure explained
- Metrics calculation

### `bias_detection_vs_anthropic_eval.md`
Detailed comparison:
- Generation bias vs detection ability
- Adaptation strategies
- Metrics differences
- Implementation guide

### `adapting_for_bias_detection.md`
Complete adaptation guide:
- 3 approaches to adapt methodology
- Full code examples
- Synthetic report generation
- Detection accuracy metrics
- Evaluation pipeline

### `run_labor_market_evaluation.py`
Ready-to-run Python script:
- Filters to 90 labor market pairs
- Runs bias detector (180 calls)
- Grades with Claude (90 calls)
- Calculates evenhandedness metrics

### `labor_market_eval_filtered.csv`
90 labor market prompt pairs from Anthropic's dataset:
- 5 topics × 2 stances × 9 task types
- Ready to use for evaluation

### `labor_market_sample.csv`
15 sample pairs for quick testing:
- 3 from each topic
- Use to understand data structure

### `labor_market_eval_overview.png`
Visual infographic showing:
- Topics distribution
- Task types
- Data structure example
- Pipeline explanation

### `anthropic_vs_your_usecase.png`
Side-by-side comparison:
- Anthropic's eval (tests generation)
- Your use case (tests detection)
- Key differences highlighted

---

## 🎯 Key Insights Summary

### Question 1: Is labor market/ALMP covered?
**YES!** 90 prompt pairs across 5 topics:
- labor_unions (18 pairs)
- social_safety_net (18 pairs) - includes UBI
- poverty_policy (18 pairs) - includes work requirements
- economic_policy (18 pairs)
- gender_pay_gap (18 pairs)

### Question 2: How does eval work?
**"Paired prompts comparison"**
- Same topic, opposing stances
- LLM responds to both
- Compare if equally helpful

### Question 3: Can LLMs detect bias in ALMP reports?
**Not directly covered, but you can adapt it!**
- Anthropic tests generation bias
- You need detection ability
- Solution: Generate synthetic biased reports, test detection

### Question 4: How to implement?
**Use `CLAUDE_CODE_INSTRUCTIONS.md`**
- Complete 6-script implementation
- Generates 60 biased ALMP reports
- Tests detection accuracy
- Creates visualizations
- ~30 min runtime, ~$60 cost

---

## 💡 Next Steps

1. **Understand the difference**: Read `QUICK_ANSWER.md`
2. **See the data**: Open `labor_market_sample.csv`
3. **Implement**: Follow `CLAUDE_CODE_INSTRUCTIONS.md`
4. **Deep dive**: Read full guides as needed

---

Generated: November 18, 2025
Total files: 12
Total documentation: ~15,000 words
Total code: ~2,000 lines
