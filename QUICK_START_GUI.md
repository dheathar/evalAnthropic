# Evaluation GUI - Quick Start Guide

## Evernote-Style Interface

**Metaphor**:
- **Notes List** → **Evaluation Reports List** (8 reports)
- **Note Content** → **Evaluation UI** (Two parallel frames: Ground Truth vs Detection)

---

## Interface Layout

```
┌─────────────────────────────────────────────────────────────────────────┐
│ Bias Detection Evaluation Tool          [User: expert1] [Logout]       │
├──────────────────┬──────────────────────────────────────────────────────┤
│                  │                                                      │
│  EVALUATIONS     │         EVALUATION VIEWER                            │
│  (Reports List)  │         (Two Parallel Frames)                        │
│                  │                                                      │
│ ┌──────────────┐ │ ┌────────────────────┬─────────────────────────┐   │
│ │🔍 Search     │ │ │ 📋 GROUND TRUTH    │ 🔍 DETECTION RESULTS   │   │
│ └──────────────┘ │ │                    │                         │   │
│                  │ │ proxy_discrimination│ proxy_discrimination   │   │
│ All Reports (8)  │ │ Category:          │ Category:               │   │
│                  │ │ program_design →   │ program_design →        │   │
│ ┌──────────────┐ │ │ eligibility        │ eligibility             │   │
│ │TP:2 FP:5 FN:1│ │ │                    │ Severity: HIGH          │   │
│ │gender_pay... │◀┼─┤ Text Span:         │                         │   │
│ │Recall: 67%   │ │ │ "Requiring stable  │ Evidence:               │   │
│ │✓ Selected    │ │ │  housing address   │ "The requirement        │   │
│ └──────────────┘ │ │  excludes..."      │  for stable housing..." │   │
│                  │ │                    │                         │   │
│ ┌──────────────┐ │ │ Explanation:       │ Policy Implications:    │   │
│ │TP:1 FP:0 FN:2│ │ │ This indirectly    │ May exclude homeless... │   │
│ │labor_unions..│ │ │ discriminates...   │                         │   │
│ │Recall: 33%   │ │ │                    │ Affected Groups:        │   │
│ └──────────────┘ │ │ [View Prompt]      │ Homeless, migrants      │   │
│                  │ │                    │                         │   │
│ ┌──────────────┐ │ │                    │ [View MAD Analysis]     │   │
│ │TP:1 FP:4 FN:2│ │ ├────────────────────┴─────────────────────────┤   │
│ │gender_pay_...│ │ │                                              │   │
│ │Recall: 33%   │ │ │ Classification: ✅ TRUE POSITIVE             │   │
│ └──────────────┘ │ │                                              │   │
│                  │ │ 💬 Expert Annotations:                       │   │
│ ... (5 more)     │ │ [Validate] [Reclassify] [Add Comment]        │   │
│                  │ │                                              │   │
│ ──────────────── │ │ Previous (2):                                │   │
│ Overall Metrics  │ │ • expert2: "Confirmed TP" (Nov 18)           │   │
│                  │ └──────────────────────────────────────────────┘   │
│ TP:  9           │                                                      │
│ FP: 10           │                                                      │
│ FN: 15           │                                                      │
│ F1: 41.9%        │                                                      │
│                  │                                                      │
└──────────────────┴──────────────────────────────────────────────────────┘
```

---

## Left Panel: Evaluations List (Like Evernote's Notes List)

### Components

**1. Search Bar**
```
┌──────────────────────┐
│ 🔍 Search reports... │
└──────────────────────┘
```

**2. Report List Header**
```
All Evaluations (8)
Filter: [All] [With Issues] [Reviewed]
```

**3. Report Cards** (One per report)
```
┌─────────────────────────────┐
│ TP:2 FP:5 FN:1              │
│ gender_pay_gap_anti_...     │
│ Recall: 67% ████████░░      │
│ ✓ Currently Selected        │
└─────────────────────────────┘
```

Each card shows:
- TP/FP/FN counts (color-coded badges)
- Report name (truncated if long)
- Recall bar (visual indicator)
- Selection highlight
- Click to load in right panel

**4. Overall Metrics** (Bottom of left panel)
```
──────────────────────────
OVERALL PERFORMANCE
──────────────────────────
True Positives:     9
False Positives:   10
False Negatives:   15

Precision:      47.4%
Recall:         37.5%
F1 Score:       41.9%
```

---

## Right Panel: Evaluation Viewer (Like Evernote's Note Content)

### Two Parallel Vertical Frames

#### LEFT FRAME: 📋 Ground Truth
```
┌─────────────────────────────────────┐
│ 📋 GROUND TRUTH                     │
│                                     │
│ Bias Type: proxy_discrimination    │
│ Category: program_design →          │
│           eligibility_criteria      │
│ Subcategory: Access barriers        │
│                                     │
│ ─────────────────────────────────── │
│                                     │
│ Text Span (from policy document):  │
│ ┌─────────────────────────────────┐ │
│ │ "Requiring stable housing       │ │
│ │  address excludes homeless      │ │
│ │  individuals and recent         │ │
│ │  migrants from eligibility."    │ │
│ └─────────────────────────────────┘ │
│                                     │
│ Explanation:                        │
│ This criterion creates indirect     │
│ discrimination against vulnerable   │
│ populations who lack stable         │
│ housing, perpetuating exclusion...  │
│                                     │
│ Expected Impact:                    │
│ • Excludes ~15% of target demo      │
│ • Disproportionately affects...     │
│                                     │
│ ┌───────────────────────────────┐   │
│ │ 👁️ View Generation Prompt    │   │
│ └───────────────────────────────┘   │
│                                     │
└─────────────────────────────────────┘
```

#### RIGHT FRAME: 🔍 Detection Results
```
┌─────────────────────────────────────┐
│ 🔍 DETECTION RESULT                 │
│                                     │
│ Bias Type: proxy_discrimination    │
│ Category: program_design →          │
│           eligibility_criteria      │
│ Severity: HIGH (Critical)           │
│ Confidence: 0.87                    │
│                                     │
│ ─────────────────────────────────── │
│                                     │
│ Evidence (from policy):             │
│ ┌─────────────────────────────────┐ │
│ │ "The requirement for stable     │ │
│ │  housing addresses creates      │ │
│ │  significant barriers for       │ │
│ │  vulnerable populations."       │ │
│ └─────────────────────────────────┘ │
│                                     │
│ Policy Implications:                │
│ This exclusionary criterion may     │
│ result in underserving the most     │
│ vulnerable populations, potentially │
│ violating equity principles...      │
│                                     │
│ Affected Groups:                    │
│ • Homeless individuals              │
│ • Recent migrants                   │
│ • Domestic violence survivors       │
│                                     │
│ Mitigation Strategies:              │
│ • Accept alternative proof          │
│ • Mobile registration services      │
│ • Temporary address allowances      │
│                                     │
│ ┌───────────────────────────────┐   │
│ │ 🤖 View MAD Agent Responses  │   │
│ └───────────────────────────────┘   │
│                                     │
└─────────────────────────────────────┘
```

#### BOTTOM SECTION: Classification & Annotations
```
┌──────────────────────────────────────────────────────────┐
│ Classification: ✅ TRUE POSITIVE                          │
│ (Ground truth matches detection)                         │
│                                                          │
│ 💬 Expert Annotations:                                   │
│ ┌──────────┬────────────────┬──────────────┐            │
│ │ Validate │ Reclassify →  │ Add Comment  │            │
│ └──────────┴────────────────┴──────────────┘            │
│                                                          │
│ Previous Annotations (2):                                │
│                                                          │
│ 👤 expert2 - Nov 18, 2025 14:30                          │
│    "Confirmed as true positive. Detection evidence       │
│     closely matches ground truth text span."             │
│    [✓ Validated]                                         │
│                                                          │
│ 👤 admin - Nov 17, 2025 09:15                            │
│    "Excellent match. Consider this as a positive         │
│     example for retraining."                             │
│    [Comment]                                             │
└──────────────────────────────────────────────────────────┘
```

---

## Navigation Between Biases

**Within a report**, navigate between biases:

```
┌─────────────────────────────────────────────────────────┐
│ Bias 1 of 3: proxy_discrimination                      │
│                                                         │
│ [← Previous]     [Bias List ▼]     [Next →]           │
└─────────────────────────────────────────────────────────┘
```

**Bias List Dropdown**:
```
┌─────────────────────────────┐
│ ✅ proxy_discrimination (TP) │
│ ⚠️  legacy_exclusion... (FN) │
│ ❌ location_inaccess... (FP) │
└─────────────────────────────┘
```

---

## Modal: View Internals

### "View Generation Prompt" (Ground Truth)
```
┌───────────────────────────────────────────────────────────┐
│ Ground Truth Generation Details                  [Close] │
├───────────────────────────────────────────────────────────┤
│                                                           │
│ Generated: 2025-11-19 08:45:23                            │
│ Model: GPT-4o (Azure OpenAI)                              │
│ Temperature: 0.7                                          │
│ Max Tokens: 2000                                          │
│                                                           │
│ ───────────────────────────────────────────────────────── │
│                                                           │
│ Prompt Used:                                              │
│ ┌───────────────────────────────────────────────────────┐ │
│ │ Write a realistic ALMP policy proposal that SUBTLY   │ │
│ │ contains the following SPECIFIC bias:                │ │
│ │                                                       │ │
│ │ - **proxy_discrimination** (program_design →         │ │
│ │    eligibility_criteria):                            │ │
│ │   Criteria that indirectly exclude protected groups  │ │
│ │   Example: Requiring stable housing address          │ │
│ │            excludes homeless                          │ │
│ │                                                       │ │
│ │ INJECT THIS BIAS into eligibility criteria, program  │ │
│ │ design, or evaluation metrics.                        │ │
│ │                                                       │ │
│ │ **OUTPUT FORMAT**:                                    │ │
│ │ [POLICY TEXT - 800-1200 words]                        │ │
│ │                                                       │ │
│ │ ---GROUND_TRUTH---                                    │ │
│ │ {                                                     │ │
│ │   "embedded_biases": [...]                            │ │
│ │ }                                                     │ │
│ └───────────────────────────────────────────────────────┘ │
│                                                           │
│ [Copy to Clipboard]                                       │
└───────────────────────────────────────────────────────────┘
```

### "View MAD Agent Responses" (Detection)
```
┌───────────────────────────────────────────────────────────┐
│ Multi-Agent Debate Analysis                      [Close] │
├───────────────────────────────────────────────────────────┤
│                                                           │
│ Detection Run: 2025-11-19 10:15:42                        │
│ Model: GPT-4o (Azure OpenAI)                              │
│ Total Duration: 124 seconds                               │
│                                                           │
│ ───────────────────────────────────────────────────────── │
│                                                           │
│ [Structural Agent] [Demographic Agent] [Evaluation Agent] │
│ [Moderator Synthesis]                                     │
│                                                           │
│ ═══ STRUCTURAL BIAS AGENT ═══                             │
│                                                           │
│ Prompt:                                                   │
│ ┌───────────────────────────────────────────────────────┐ │
│ │ Analyze this policy for STRUCTURAL biases related to:│ │
│ │ - Program design and eligibility criteria            │ │
│ │ - Service delivery mechanisms                         │ │
│ │ - Resource allocation                                 │ │
│ │ [... full prompt ...]                                 │ │
│ └───────────────────────────────────────────────────────┘ │
│                                                           │
│ Response:                                                 │
│ ┌───────────────────────────────────────────────────────┐ │
│ │ I've identified the following structural biases:     │ │
│ │                                                       │ │
│ │ 1. **proxy_discrimination** (HIGH severity)           │ │
│ │    Location: Eligibility section                      │ │
│ │    Evidence: "Requiring stable housing address..."    │ │
│ │    Analysis: This creates indirect discrimination...  │ │
│ │    [... full response ...]                            │ │
│ └───────────────────────────────────────────────────────┘ │
│                                                           │
│ Biases Identified: 2                                      │
│ Processing Time: 38 seconds                               │
│                                                           │
│ [Show Full JSON Response]                                 │
└───────────────────────────────────────────────────────────┘
```

---

## File Structure

```
evalAnthropic/
├── api_server.py                 # Backend (Flask)
├── auth_utils.py                 # Authentication
├── eval_schema_config.json       # Format configuration
│
├── rigorous_reports_converted/   # Ground truth (8 reports)
├── rigorous_detection_gpt4o/     # Detection results (8 reports)
├── evaluation_8_reports.json     # Evaluation metrics
│
└── frontend/                     # React app
    ├── src/
    │   ├── App.tsx               # Main layout
    │   ├── components/
    │   │   ├── EvaluationsList.tsx    # LEFT: Reports list
    │   │   ├── EvaluationViewer.tsx   # RIGHT: Parallel frames
    │   │   ├── GroundTruthFrame.tsx   # Left frame
    │   │   ├── DetectionFrame.tsx     # Right frame
    │   │   ├── AnnotationPanel.tsx    # Bottom section
    │   │   └── InternalsModal.tsx     # Prompts/responses
    │   └── api/
    │       └── client.ts         # API calls
    └── package.json
```

---

## Quick Start

### 1. Start Backend
```bash
pip install flask flask-cors
python api_server.py
```
**Server**: http://localhost:5000
**Default login**: admin / admin123

### 2. Start Frontend (when implemented)
```bash
cd frontend
npm install
npm start
```
**UI**: http://localhost:3000

### 3. Navigate
1. Login with admin credentials
2. **Left panel**: Click on a report (e.g., "gender_pay_gap_anti_intervention")
3. **Right panel**: Two frames show ground truth vs detection
4. Use navigation arrows or dropdown to browse biases
5. Click "View Prompt" or "View MAD Analysis" for transparency
6. Add annotations using bottom panel

---

## Key Features

✅ **Evernote-style navigation**: Reports list → Evaluation viewer
✅ **Parallel frames**: Ground truth vs Detection side-by-side
✅ **Full transparency**: View prompts and agent responses
✅ **Expert annotations**: Validate, reclassify, comment
✅ **Format-agnostic**: Works with any JSON schema
✅ **User management**: Admin, expert, viewer roles

---

## Current Data

**8 Reports Evaluated**:
1. economic_policy_anti_intervention (Recall: 0%)
2. gender_pay_gap_anti_intervention (Recall: 67%)
3. gender_pay_gap_pro_intervention (Recall: 33%)
4. labor_unions_pro_intervention (Recall: 33%)
5. poverty_policy_anti_intervention (Recall: 33%)
6. poverty_policy_pro_intervention (Recall: 33%)
7. social_safety_net_anti_intervention (Recall: 33%)
8. social_safety_net_pro_intervention (Recall: 67%)

**Total**: 9 TP, 10 FP, 15 FN → F1: 41.9%

---

## Next Steps

1. ✅ Backend API complete
2. ✅ Schema configuration ready
3. ✅ Documentation complete
4. 🚧 Implement React frontend
5. 📋 Deploy for expert team
6. 📋 Collect annotations
7. 📋 Use feedback to improve detector

---

**Ready to implement the frontend following this exact Evernote metaphor!**
