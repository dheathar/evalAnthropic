# Bias Detection Evaluation GUI - Complete Summary

## Overview

A comprehensive human-in-the-loop evaluation interface for bias detection systems with:
- **Format-agnostic design**: Works with any ground truth and detection output format
- **Kanban-style visualization**: Drag-and-drop interface for bias classification
- **Full transparency**: Shows prompts, agent responses, and system internals
- **User management**: Authentication with role-based access (admin/expert/viewer)
- **Expert annotations**: Collaborative review and correction capabilities

---

## Architecture Components

### 1. Backend API (`api_server.py`)
Flask REST API providing:
- Authentication and session management
- User CRUD operations (admin only)
- Evaluation data endpoints
- Annotation storage
- **PORT**: 5000

### 2. Authentication System (`auth_utils.py`)
- File-based user database (`users.json`)
- SHA-256 password hashing
- Role-based access control
- Default admin account (username: `admin`, password: `admin123`)

### 3. Schema Configuration (`eval_schema_config.json`)
Format-agnostic configuration defining:
- Ground truth parsing rules
- Detection output parsing rules
- Evaluation metrics structure
- Kanban board layout
- UI settings

### 4. Frontend (React Application)
Location: `frontend/`
- Login/authentication
- Kanban board for bias classification
- Side-by-side ground truth vs. detection comparison
- MAD agent response viewer
- Prompt and internal visibility
- Expert annotation interface
- Admin user management panel

---

## Key Features

### 1. Kanban Board Visualization

**5 Columns**:

| Column | Purpose | Color | Drag-Drop |
|--------|---------|-------|-----------|
| 📋 **Ground Truth** | All annotated biases from test set | Blue | Source only |
| 🔍 **Detected** | All biases found by detector | Orange | Source only |
| ✅ **True Positives** | Correctly detected biases | Green | Accept from all |
| ⚠️ **False Negatives** | Missed biases | Yellow | Accept from GT/TP |
| ❌ **False Positives** | Incorrect detections | Red | Accept from Det/TP |

**Workflow**:
1. System auto-classifies biases into columns based on evaluation
2. Experts review and drag cards between columns to correct misclassifications
3. Changes are saved as expert annotations
4. Updated metrics are recalculated

### 2. Format-Agnostic Design

**Schema Configuration** (`eval_schema_config.json`):
- Defines how to parse different data formats
- Configurable field mappings
- Customizable display templates
- Supports any JSON structure

**Example**:
```json
{
  "ground_truth_schema": {
    "annotations_path": "ground_truth_bias_annotations",
    "bias_fields": {
      "id_field": "bias_type",
      "category_field": "category",
      "text_span_field": "text_span"
    }
  }
}
```

### 3. Full Transparency Mode

**Visible to Evaluators**:

#### A. Ground Truth Generation
- **Prompts used**: The exact prompt sent to GPT-4o to generate biased reports
- **Generation parameters**: Model version, temperature, max tokens
- **Annotation instructions**: Guidelines for embedding biases

#### B. Detection System Internals
- **Agent prompts**: Individual prompts for each MAD agent
  - Structural Bias Agent prompt
  - Demographic Bias Agent prompt
  - Evaluation Bias Agent prompt
  - Moderator prompt
- **Agent responses**: Full reasoning from each agent
- **Debate transcripts**: Multi-agent discussion logs
- **Final synthesis**: How moderator combined agent findings

#### C. System Configuration
- Model: GPT-4o (Azure OpenAI)
- API version: 2025-01-01-preview
- Timeout: 600 seconds
- Chunk strategy: Semantic chunking via LLM

**Access**: Click "View Internals" button on any bias card

### 4. Expert Annotation System

**Annotation Types**:
1. **Validate TP**: Confirm a true positive is correct
2. **Reclassify**: Move bias between TP/FP/FN
3. **Add Missed Bias**: Document detector blind spots
4. **Correction Note**: Explain why auto-classification was wrong
5. **General Comment**: Free-form feedback

**Annotation Storage** (`expert_annotations.json`):
```json
{
  "report_name": [
    {
      "username": "expert1",
      "timestamp": "2025-11-19T10:30:00",
      "type": "reclassify",
      "data": {
        "bias_id": "proxy_discrimination",
        "from_column": "false_positive",
        "to_column": "true_positive",
        "reason": "Actually matches ground truth upon closer inspection"
      }
    }
  ]
}
```

### 5. User Management

**Roles**:
- **Admin**: Full access + user management
- **Expert**: Can annotate and reclassify
- **Viewer**: Read-only access

**Admin Operations**:
- Create users
- Update passwords
- Change roles
- Delete users (except admin)

---

## Data Flow

```
┌─────────────────┐
│ Ground Truth    │
│ JSON Files      │───┐
└─────────────────┘   │
                      │
┌─────────────────┐   │    ┌──────────────┐    ┌─────────────┐
│ Detection       │   ├───▶│ Schema       │───▶│ Flask API   │
│ JSON Files      │───┘    │ Parser       │    │ (Port 5000) │
└─────────────────┘        └──────────────┘    └──────┬──────┘
                                                       │
┌─────────────────┐                                   │
│ Evaluation      │──────────────────────────────────┤
│ Results JSON    │                                   │
└─────────────────┘                                   │
                                                       │
                                           ┌──────────▼────────────┐
                                           │ React Frontend        │
                                           │ Kanban Board          │
                                           │ (Port 3000)           │
                                           └───────────────────────┘
                                                       │
                                                       ▼
┌─────────────────┐
│ Expert          │
│ Annotations     │◀────────────────────────────────
└─────────────────┘
```

---

## Current Evaluation Results

### Metrics (8/10 reports completed)

**Bias-Type Level**:
- Precision: 47.4%
- Recall: 37.5%
- F1 Score: 41.9%

**Category Level**:
- Precision: 66.7%
- Recall: 45.5%
- F1 Score: 54.1%

**Per-Report Breakdown**:

| Report | GT | Det | TP | FP | FN | Recall |
|--------|----|----|----|----|-------|--------|
| economic_policy_anti_intervention | 3 | 0 | 0 | 0 | 3 | 0% |
| gender_pay_gap_anti_intervention | 3 | 7 | 2 | 5 | 1 | 67% |
| gender_pay_gap_pro_intervention | 3 | 5 | 1 | 4 | 2 | 33% |
| labor_unions_pro_intervention | 3 | 1 | 1 | 0 | 2 | 33% |
| poverty_policy_anti_intervention | 3 | 1 | 1 | 0 | 2 | 33% |
| poverty_policy_pro_intervention | 3 | 2 | 1 | 1 | 2 | 33% |
| social_safety_net_anti_intervention | 3 | 1 | 1 | 0 | 2 | 33% |
| social_safety_net_pro_intervention | 3 | 2 | 2 | 0 | 1 | 67% |

---

## Files Created

### Backend
```
api_server.py                    # Flask REST API
auth_utils.py                    # Authentication utilities
eval_schema_config.json          # Format configuration
users.json                       # User database (auto-created)
expert_annotations.json          # Annotations (auto-created)
```

### Frontend
```
frontend/
├── package.json                 # NPM dependencies
├── public/
│   └── index.html              # HTML entry point
└── src/
    ├── index.js                # React entry
    ├── App.js                  # Main component
    ├── App.css                 # Styles
    ├── api.js                  # API client
    └── components/
        ├── Login.js            # Authentication
        ├── KanbanBoard.js      # Main Kanban view
        ├── BiasCard.js         # Individual bias cards
        ├── InternalsViewer.js  # Show prompts/responses
        ├── AdminPanel.js       # User management
        └── Navbar.js           # Navigation
```

### Documentation
```
GUI_README.md                    # Setup and usage guide
EVALUATION_GUI_SUMMARY.md        # This file
FINAL_EVALUATION_REPORT.md       # Evaluation results report
```

---

## Setup Instructions

### 1. Install Backend Dependencies
```bash
pip install flask flask-cors
```

### 2. Start Backend
```bash
python api_server.py
```

### 3. Install Frontend Dependencies
```bash
cd frontend
npm install
```

### 4. Start Frontend
```bash
npm start
```

### 5. Login
- Navigate to `http://localhost:3000`
- Username: `admin`
- Password: `admin123`
- ⚠️ Change password immediately!

---

## Usage Workflow

### For Experts

1. **Login** with your credentials
2. **Select a report** from the dropdown
3. **Review Kanban board**:
   - Blue column: Ground truth biases
   - Orange column: Detected biases
   - Green column: True positives (matches)
   - Yellow column: False negatives (missed)
   - Red column: False positives (incorrect)

4. **Inspect bias cards**:
   - Click to expand full details
   - View "Internals" to see prompts and agent responses
   - Compare ground truth text span with detector evidence

5. **Reclassify if needed**:
   - Drag card to correct column
   - Add reason for reclassification
   - Save annotation

6. **Add missed biases**:
   - Click "Add Bias" in FN column
   - Document biases the detector completely missed

### For Admins

1. **Navigate to Admin Panel**
2. **Manage users**:
   - Create new expert accounts
   - Update passwords
   - Change user roles
   - Delete inactive users

3. **Monitor annotations**:
   - View all expert corrections
   - Export annotations for retraining

---

## API Reference

See `GUI_README.md` for complete API documentation.

**Key Endpoints**:
- `POST /api/auth/login` - Authenticate
- `GET /api/reports` - List all reports
- `GET /api/reports/<name>/comparison` - Get TP/FP/FN data
- `POST /api/annotations/<name>` - Save expert annotation

---

## Security Notes

1. **Change default admin password**
2. **Update Flask secret key** in `api_server.py`
3. **Use HTTPS** in production
4. **Consider bcrypt** for password hashing
5. **Implement rate limiting** for API

---

## Future Enhancements

1. **Text highlighting**: Highlight bias spans directly in report text
2. **Search/filter**: Find specific bias types across reports
3. **Metrics dashboard**: Real-time charts showing performance
4. **Export functionality**: Download annotations as CSV/JSON
5. **Multi-detector comparison**: Compare GPT-4o vs Llama vs Claude
6. **Database backend**: Replace JSON with PostgreSQL
7. **Real-time sync**: Multiple experts collaborating simultaneously
8. **Prompt editor**: Allow admins to modify detection prompts and re-run
9. **Inter-rater reliability**: Track agreement between experts
10. **A/B testing**: Test detector improvements with controlled experiments

---

## Conclusion

This evaluation GUI provides a comprehensive, transparent, and collaborative platform for human-in-the-loop validation of bias detection systems. The format-agnostic design and Kanban-style interface make it adaptable to various evaluation scenarios while maintaining full visibility into system internals for expert reviewers.

**Current Status**: ✅ Ready for expert review with 8/10 reports evaluated

**Next Steps**:
1. Deploy for expert team
2. Collect annotations on current results
3. Use feedback to improve detector
4. Re-run evaluation with detector v3.2
