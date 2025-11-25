# Bias Detection Evaluation GUI - Final Specification

## Design Pattern: Evernote-Style Three-Panel Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│ Navbar: User (expert1) | Logout | Admin Panel                       │
├───────────┬──────────────────┬───────────────────────────────────────┤
│           │                  │                                       │
│  LEFT     │     MIDDLE       │            RIGHT PANEL                │
│  SIDEBAR  │     PANEL        │        (SPLIT COMPARISON)             │
│           │                  │                                       │
│ ┌───────┐ │ ┌──────────────┐ │ ┌───────────────────────────────────┐ │
│ │Report │ │ │Bias Preview  │ │ │ 📋 GROUND TRUTH                   │ │
│ │List   │ │ │[TP] proxy_...│ │ │                                   │ │
│ │       │ │ │Category:...  │ │ │ Bias Type: proxy_discrimination   │ │
│ │[8]    │ │ │              │ │ │ Category: program_design →        │ │
│ │gender │ │ ├──────────────┤ │ │          eligibility_criteria     │ │
│ │_pay   │ │ │[FN] hardest  │ │ │                                   │ │
│ │_gap...│ │ │_to_serve...  │ │ │ Text Span:                        │ │
│ │       │ │ │Category:...  │ │ │ "Requiring stable housing..."     │ │
│ │       │ │ │              │ │ │                                   │ │
│ │Filters│ │ ├──────────────┤ │ │ Explanation:                      │ │
│ │[✓] TP │ │ │[FP] location │ │ │ "This indirectly excludes..."     │ │
│ │[✓] FN │ │ │_inaccess...  │ │ │                                   │ │
│ │[✓] FP │ │ │Category:...  │ │ │ [View Generation Prompt]          │ │
│ │       │ │ │              │ │ │                                   │ │
│ │Tags   │ │ │              │ │ ├───────────────────────────────────┤ │
│ │prog.. │ │ │              │ │ │                                   │ │
│ │demo.. │ │ │Search: [___] │ │ │ 🔍 DETECTION RESULT               │ │
│ │eval.. │ │ │              │ │ │                                   │ │
│ └───────┘ │ └──────────────┘ │ │ Bias Type: proxy_discrimination   │ │
│           │                  │ │ Category: program_design →        │ │
│  Metrics  │  24 biases       │ │          eligibility_criteria     │ │
│           │                  │ │ Severity: HIGH                     │ │
│  TP: 9    │                  │ │                                   │ │
│  FP: 10   │                  │ │ Evidence:                         │ │
│  FN: 15   │                  │ │ "The requirement for stable..."   │ │
│           │                  │ │                                   │ │
│  F1:41.9% │                  │ │ Policy Implications:              │ │
│           │                  │ │ "This may exclude homeless..."    │ │
│           │                  │ │                                   │ │
│           │                  │ │ [View Agent Prompts & Responses]  │ │
│           │                  │ │                                   │ │
│           │                  │ ├───────────────────────────────────┤ │
│           │                  │ │                                   │ │
│           │                  │ │ 💬 EXPERT ANNOTATIONS             │ │
│           │                  │ │                                   │ │
│           │                  │ │ [Validate] [Reclassify] [Comment] │ │
│           │                  │ │                                   │ │
│           │                  │ │ Previous Annotations:             │ │
│           │                  │ │ • expert2: "Confirmed TP"         │ │
│           │                  │ │   2025-11-18 14:30                │ │
│           │                  │ └───────────────────────────────────┘ │
└───────────┴──────────────────┴───────────────────────────────────────┘
```

---

## Panel Descriptions

### LEFT SIDEBAR (250px wide)

**Section 1: Report List**
- List of all 8 completed reports
- Each report shows:
  - Report name (formatted nicely)
  - Report-level metrics (TP/FP/FN counts)
  - Recall percentage with color indicator
- Selected report highlighted
- Click to switch between reports

**Section 2: Filters**
- Checkboxes for:
  - [✓] Show True Positives (Green)
  - [✓] Show False Negatives (Yellow)
  - [✓] Show False Positives (Red)
- All checked by default

**Section 3: Tags/Categories**
- Clickable tags for bias categories:
  - `program_design` (count)
  - `demographic_biases` (count)
  - `evaluation_biases` (count)
  - `structural_biases` (count)
- Click to filter middle panel

**Section 4: Overall Metrics**
- Bias-Type Level:
  - TP: 9
  - FP: 10
  - FN: 15
  - F1: 41.9%
- Category Level:
  - F1: 54.1%

### MIDDLE PANEL (350px wide, scrollable)

**Header**:
- Current report name
- Total bias count
- Search box: "Search biases..."

**Bias List**:
- Each bias card shows:
  - Classification badge (TP/FP/FN) with color
  - Bias type (bold)
  - Category → Subcategory
  - Short preview of text/evidence
  - Match indicator (for TP: shows both GT and Detected)
- Color-coded left border:
  - Green: True Positive
  - Yellow: False Negative
  - Red: False Positive
- Click to show details in right panel
- Selected bias highlighted

**Footer**:
- Showing X of Y biases
- Filter/sort options

### RIGHT PANEL (Remaining space, split vertically)

**Top Half: Ground Truth (if applicable)**
```
┌────────────────────────────────────────┐
│ 📋 GROUND TRUTH                        │
├────────────────────────────────────────┤
│ Bias Type: proxy_discrimination        │
│ Category: program_design →             │
│           eligibility_criteria         │
│                                        │
│ Text Span (from policy):               │
│ ┌────────────────────────────────────┐ │
│ │ "Requiring stable housing address  │ │
│ │  excludes homeless individuals"    │ │
│ └────────────────────────────────────┘ │
│                                        │
│ Explanation:                           │
│ This criterion indirectly             │
│ discriminates against homeless        │
│ populations...                        │
│                                        │
│ ┌──────────────────────────────────┐  │
│ │ 👁️ View Generation Prompt       │  │
│ └──────────────────────────────────┘  │
└────────────────────────────────────────┘
```

**Bottom Half: Detection Result (if applicable)**
```
┌────────────────────────────────────────┐
│ 🔍 DETECTION RESULT                    │
├────────────────────────────────────────┤
│ Bias Type: proxy_discrimination        │
│ Category: program_design →             │
│           eligibility_criteria         │
│ Severity: HIGH (Critical)              │
│ Affected Groups: Homeless, migrants    │
│                                        │
│ Evidence:                              │
│ ┌────────────────────────────────────┐ │
│ │ "The requirement for stable        │ │
│ │  housing addresses creates         │ │
│ │  barriers for..."                  │ │
│ └────────────────────────────────────┘ │
│                                        │
│ Policy Implications:                   │
│ This exclusion may result in...       │
│                                        │
│ Mitigation Strategies:                │
│ • Alternative proof of identity       │
│ • Mobile registration services        │
│                                        │
│ ┌──────────────────────────────────┐  │
│ │ 🤖 View MAD Agent Analysis       │  │
│ └──────────────────────────────────┘  │
└────────────────────────────────────────┘
```

**Bottom Section: Expert Annotations**
```
┌────────────────────────────────────────┐
│ 💬 EXPERT ANNOTATIONS                  │
├────────────────────────────────────────┤
│ Classification:                        │
│ ● True Positive                        │
│   (auto-classified, drag to change)    │
│                                        │
│ [ Validate ✓ ] [ Reclassify → ]       │
│ [ Add Comment ]                        │
│                                        │
│ ─────────────────────────────────────  │
│                                        │
│ Previous Annotations (2):              │
│                                        │
│ 👤 expert2                             │
│ "Confirmed as true positive. Good      │
│  match between ground truth and        │
│  detection evidence."                  │
│ 📅 2025-11-18 14:30                    │
│                                        │
│ 👤 admin                               │
│ "Consider adding more context about    │
│  affected populations."                │
│ 📅 2025-11-17 09:15                    │
└────────────────────────────────────────┘
```

---

## Key Features

### 1. Format-Agnostic Design

**Schema Configuration** (`eval_schema_config.json`):
```json
{
  "ground_truth_schema": {
    "file_pattern": "rigorous_reports_converted/*.json",
    "annotations_path": "ground_truth_bias_annotations",
    "bias_fields": {
      "id_field": "bias_type",
      "category_field": "category",
      "text_span_field": "text_span"
    }
  },
  "detection_schema": {
    "file_pattern": "rigorous_detection_gpt4o/*_detection.json",
    "detections_path": "detailed_findings",
    "severity_levels": ["critical_biases", "high_priority_biases", ...]
  }
}
```

**Supports Any Format**:
- Customize field paths via JSON pointers
- Map different field names
- Support nested structures
- Configure display templates

### 2. Transparency: View Internals

**"View Generation Prompt" Button** (Ground Truth):
Shows:
- Exact prompt sent to GPT-4o to generate the biased policy
- Model parameters (temperature, max_tokens)
- Timestamp
- Any special instructions

**"View MAD Agent Analysis" Button** (Detection):
Shows in expandable sections:
- **Structural Bias Agent**:
  - Prompt used
  - Agent's response
  - Biases identified
- **Demographic Bias Agent**:
  - Prompt used
  - Agent's response
  - Biases identified
- **Evaluation Bias Agent**:
  - Prompt used
  - Agent's response
  - Biases identified
- **Moderator Synthesis**:
  - Prompt used
  - Debate summary
  - Final classification decisions

**System Configuration** (Always visible):
- Model: GPT-4o (Azure OpenAI)
- API Version: 2025-01-01-preview
- Timeout: 600 seconds
- Chunking: Semantic (LLM-based)

### 3. Side-by-Side Comparison

**For True Positives**:
- Top half shows ground truth
- Bottom half shows detection
- Visual highlighting of matching elements
- Diff-style view for text spans

**For False Negatives**:
- Top half shows ground truth (what should have been found)
- Bottom half shows "NOT DETECTED" message
- Explanation of why this is problematic

**For False Positives**:
- Top half shows "NO GROUND TRUTH" message
- Bottom half shows detection (what was incorrectly found)
- Potential reasons for false positive

### 4. Expert Annotation Workflow

**Actions Available**:
1. **Validate**: Confirm auto-classification is correct
2. **Reclassify**:
   - Select new classification (TP/FP/FN)
   - Provide reason for reclassification
   - System recalculates metrics
3. **Add Comment**: Free-form feedback
4. **Add Missed Bias**: Document completely missed bias (FN only)

**Annotation Tracking**:
- Username and timestamp
- Annotation history visible to all experts
- Export annotations as JSON

### 5. Advanced Filtering & Search

**Search**:
- Full-text search across bias types, categories, evidence, text spans
- Highlight matching terms
- Real-time results

**Filters**:
- By classification (TP/FP/FN)
- By category
- By severity (for detections)
- By expert annotation status (validated/pending)

**Sort Options**:
- Alphabetical (bias type)
- By severity
- By annotation count
- By match confidence

---

## Technical Implementation

### Backend (Flask API)

**File**: `api_server.py`

**Key Endpoints**:
```python
# Reports
GET  /api/reports                    # List all reports
GET  /api/reports/<name>             # Get report data
GET  /api/reports/<name>/comparison  # Get TP/FP/FN classification

# Biases
GET  /api/reports/<name>/biases      # List all biases for a report
GET  /api/biases/<bias_id>           # Get full bias details
GET  /api/biases/<bias_id>/internals # Get prompts & agent responses

# Annotations
GET  /api/annotations/<report_name>  # Get all annotations
POST /api/annotations                # Save new annotation
PUT  /api/annotations/<id>           # Update annotation

# User management (covered earlier)
POST /api/auth/login
POST /api/auth/logout
GET  /api/users                      # Admin only
POST /api/users                      # Admin only
```

### Frontend (React + TypeScript recommended)

**Main Components**:
```
src/
├── App.tsx                  # Main layout
├── components/
│   ├── LeftSidebar.tsx      # Reports, filters, metrics
│   ├── MiddlePanel.tsx      # Bias list with previews
│   ├── RightPanel.tsx       # Split comparison view
│   ├── GroundTruthView.tsx  # Top half of right panel
│   ├── DetectionView.tsx    # Bottom half of right panel
│   ├── AnnotationPanel.tsx  # Annotation interface
│   ├── InternalsModal.tsx   # Prompts/agents modal
│   └── Login.tsx            # Authentication
├── hooks/
│   ├── useReports.ts        # Fetch reports
│   ├── useBiases.ts         # Fetch biases
│   └── useAnnotations.ts    # Manage annotations
├── api/
│   └── client.ts            # Axios API client
└── types/
    ├── Report.ts
    ├── Bias.ts
    └── Annotation.ts
```

**State Management**:
- React Context for global state (user, selected report)
- React Query for server state caching
- Local state for UI (filters, search)

---

## User Roles & Permissions

| Feature | Viewer | Expert | Admin |
|---------|--------|--------|-------|
| View reports | ✓ | ✓ | ✓ |
| View biases | ✓ | ✓ | ✓ |
| View internals | ✓ | ✓ | ✓ |
| Add annotations | ✗ | ✓ | ✓ |
| Reclassify biases | ✗ | ✓ | ✓ |
| Manage users | ✗ | ✗ | ✓ |
| View all annotations | ✓ | ✓ | ✓ |
| Export data | ✗ | ✓ | ✓ |

---

## Data Flow Example

**User Action**: Expert clicks on "proxy_discrimination" in middle panel

```
1. Frontend detects click event
   ↓
2. Fetches bias details: GET /api/biases/proxy_discrimination
   ↓
3. Response includes:
   - Ground truth data (if exists)
   - Detection data (if exists)
   - Classification (TP/FP/FN)
   - Previous annotations
   ↓
4. Right panel updates:
   - Top half shows ground truth
   - Bottom half shows detection
   - Highlights matching elements
   - Loads previous annotations
   ↓
5. User can now:
   - View internals (click button → modal)
   - Add annotation (click button → form)
   - Reclassify (drag to new category)
```

---

## Setup & Deployment

### Development Setup
```bash
# Backend
pip install flask flask-cors
python api_server.py  # Runs on port 5000

# Frontend
cd frontend
npm install
npm start  # Runs on port 3000
```

### Production Deployment
```bash
# Backend (with gunicorn)
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 api_server:app

# Frontend (build & serve)
cd frontend
npm run build
# Serve build/ directory with nginx or similar
```

---

## Security Checklist

- [x] Password hashing (SHA-256, upgrade to bcrypt recommended)
- [x] Session management
- [x] Role-based access control
- [ ] HTTPS in production
- [ ] Rate limiting on API
- [ ] Input validation
- [ ] SQL injection protection (not applicable - using JSON files)
- [ ] XSS protection (React handles by default)
- [ ] CSRF tokens
- [ ] Secure session cookies

---

## Current Status

✅ **Completed**:
1. Backend API with authentication
2. Schema configuration system
3. Evaluation results (8/10 reports)
4. Documentation and specifications

🚧 **In Progress**:
1. React frontend implementation
2. Evernote-style UI components

📋 **Todo**:
1. Internals modal implementation
2. Annotation persistence
3. Export functionality
4. Deployment scripts

---

## Conclusion

This Evernote-style interface provides an intuitive, transparent, and collaborative platform for expert evaluation of bias detection systems. The three-panel layout offers:

- **Left**: Quick navigation and filtering
- **Middle**: Efficient bias browsing
- **Right**: Detailed side-by-side comparison

Combined with format-agnostic design and full transparency (prompts, agent responses, system configuration), this GUI enables rigorous human-in-the-loop validation of bias detection performance.

**Next Step**: Implement the React frontend following this specification.
