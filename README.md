# Bias Detection Evaluation System

A comprehensive evaluation framework for testing bias detection systems on Active Labor Market Program (ALMP) policy documents using the Multi-Agent Debate (MAD) v3.1 methodology.

## 📋 Overview

This system provides:
- **Multi-Agent Debate (MAD) v3.1** framework with 4 specialized agents for robust bias detection
- **Synthetic ALMP Report Generation** with embedded ground truth bias annotations
- **Interactive React GUI** for comparing detection results against ground truth
- **Session-Based Evaluation** for comparing different models (GPT-4o, Azure Llama, etc.)
- **63-Type Bias Taxonomy** covering labor market policy domains

## 🎯 Key Features

### 1. Multi-Agent Debate Architecture
- 4 specialized agents with distinct perspectives (Conservative, Liberal, Moderate, Adversarial)
- Temperature-varied reasoning for diverse bias detection
- Moderator-synthesized final decisions
- Detailed reasoning traces for transparency

### 2. Ground Truth Generation
- Synthetic ALMP policy reports with intentionally embedded biases
- Structured annotations with:
  - Bias type and category from 63-type taxonomy
  - Text spans showing exact biased content
  - Explanations of why the content is biased
  - Affected demographic groups
  - Severity levels

### 3. Interactive Evaluation GUI
Built with React and Flask, featuring:
- **Ground Truth Document View**: Full policy text with design specifications
- **Detection Results Comparison**: Side-by-side ground truth vs. detected biases
- **Agent Architecture View**: MAD v3.1 agent configurations and roles
- **Prompts View**: Actual prompts used for each agent
- **Navigation**: Browse True Positives, False Negatives, and False Positives

### 4. Labor Market Policy Focus
Covers key ALMP topics:
- Labor unions and collective bargaining
- Social safety nets and Universal Basic Income (UBI)
- Poverty policy and work requirements
- Economic policy (regulation vs free markets)
- Gender pay gap and equity policies

## 🚀 Quick Start

### Prerequisites
```bash
# Python environment
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Frontend (React)
cd frontend
npm install
```

### Running the System

**1. Start the Backend API**
```bash
venv\Scripts\python api_server.py
# Runs on http://localhost:5001
```

**2. Start the Frontend**
```bash
cd frontend
npm start
# Opens browser at http://localhost:3000
```

**3. View Evaluation Results**
- Select a session from the sidebar (e.g., "GPT-4o Evaluation")
- Choose a report document
- Navigate through True Positives, False Negatives, and False Positives
- Compare ground truth annotations with detection results

## 📁 Project Structure

```
├── api_server.py              # Flask REST API for evaluation data
├── bias_detector_v3.1.py      # MAD v3.1 detection engine
├── bias_taxonomy.py           # 63-type bias taxonomy
├── frontend/                  # React evaluation GUI
│   ├── src/
│   │   ├── components/
│   │   │   ├── EvaluationViewer.js    # Main comparison view
│   │   │   ├── GroundTruthFrame.js    # Ground truth display
│   │   │   └── DetectionFrame.js      # Detection results display
│   │   └── App.js
│   └── package.json
├── evaluation_gpt4o/          # GPT-4o session results
├── evaluation_llama/          # Llama session results
├── config/                    # MAD agent configurations
└── docs/                      # Documentation files
```

## 📊 Evaluation Metrics

The system calculates:
- **Precision**: % of detected biases that are actually biased
- **Recall**: % of actual biases successfully detected
- **F1 Score**: Harmonic mean of precision and recall
- **Per-Topic Performance**: Breakdown by labor market topic
- **Per-Category Performance**: Breakdown by bias type

Example metrics:
```
Overall Performance:
  Precision: 88.2%
  Recall: 76.9%
  F1 Score: 82.2%

By Topic:
  labor_unions............... 85.7%
  social_safety_net.......... 81.3%
  poverty_policy............. 78.9%
```

## 🔧 Configuration

### Azure OpenAI Setup
Edit `azure_config.py`:
```python
AZURE_API_KEY = "your-key-here"
AZURE_ENDPOINT = "https://your-endpoint.openai.azure.com/"
AZURE_API_VERSION = "2025-01-01-preview"
MODEL_NAME = "gpt-4o"  # or "llama-3.3-70b"
```

### MAD Agent Configuration
Edit `config/almp_bias_taxonomy.yaml` to customize:
- Agent personas and roles
- Temperature settings
- Voting behaviors
- Prompt templates

## 📖 Key Documentation Files

### Current System
- **GUI_README.md**: Detailed GUI usage guide
- **QUICK_START_GUI.md**: Step-by-step GUI startup
- **MAD_API_IMPLEMENTATION.md**: API endpoint documentation
- **EVALUATION_README.md**: Evaluation methodology

### Historical Context
The project evolved from analyzing Anthropic's political neutrality evaluation dataset. Historical files related to that work include:
- **anthropic_eval_analysis_for_labor_market.md**: Analysis of Anthropic's eval dataset
- **bias_detection_vs_anthropic_eval.md**: Comparison of approaches
- **labor_market_eval_filtered.csv**: 90 labor market prompt pairs from original dataset
- **run_labor_market_evaluation.py**: Script for Anthropic-style evaluation

These files are maintained for reference and comparison purposes, but the current system has evolved beyond that initial scope.

## 💡 Use Cases

### 1. Model Comparison
Run evaluations with different models:
```bash
# GPT-4o evaluation
python run_session1_gpt4o_fixed.py

# Llama evaluation
python run_session2_llama_fixed.py
```

### 2. Bias Taxonomy Validation
Test coverage of your 63-type bias taxonomy on labor market policies.

### 3. Detection System Development
Iterate on detection algorithms using ground truth annotations.

### 4. Policy Analysis Research
Generate synthetic biased policies for research on:
- Bias detection methodologies
- LLM political neutrality
- ALMP policy fairness

## 🔬 Research Background

This system implements a synthetic evaluation methodology for bias detection in labor market policies. Unlike paired-prompt comparison methods (like Anthropic's political neutrality eval), this approach:

1. **Generates synthetic documents** with known embedded biases
2. **Detects biases** using Multi-Agent Debate
3. **Compares results** against ground truth annotations
4. **Provides detailed analysis** of precision, recall, and bias types

The labor market policy domain was chosen for its:
- **High social impact**: ALMP policies affect millions of workers
- **Complexity**: Multiple stakeholders with competing interests
- **Measurability**: Clear demographic groups and policy outcomes

## 🤝 Contributing

To add new bias types:
1. Update `bias_taxonomy.py` with new categories
2. Add examples to synthetic report generation
3. Update agent prompts in `config/almp_bias_taxonomy.yaml`
4. Generate new evaluation sessions

To add new policy topics:
1. Extend topic list in report generation scripts
2. Create new ground truth annotations
3. Update evaluation metrics

## 📝 Citation

If you use this evaluation framework in your research:

```bibtex
@software{bias_eval_system,
  title = {Bias Detection Evaluation System for ALMP Policies},
  year = {2025},
  note = {Multi-Agent Debate v3.1 with React GUI for labor market bias evaluation}
}
```

## 📞 Support

- Review documentation in the root directory
- Check example evaluation sessions in `evaluation_gpt4o/` and `evaluation_llama/`
- Inspect MAD agent configurations in `config/`
- Examine the React GUI components in `frontend/src/components/`

---

**Current Status**: Production-ready evaluation system with full GUI, 2 example sessions (GPT-4o and Llama), and comprehensive documentation. Historical Anthropic evaluation analysis files maintained for reference.
