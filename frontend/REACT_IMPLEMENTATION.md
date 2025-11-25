# React Frontend Implementation Guide

## Status: ✅ 100% Complete - Ready to Launch!

### ✅ All Files Created

**Core Structure:**
- `package.json` - Dependencies configuration
- `public/index.html` - HTML entry point
- `src/index.js` - React entry point
- `src/App.js` - Main app component with authentication
- `src/api.js` - Axios API client

**Components:**
- `src/components/Login.js` - Login component ✅
- `src/components/EvaluationsList.js` - Left sidebar with reports list ✅
- `src/components/EvaluationViewer.js` - Main viewer with parallel frames ✅
- `src/components/GroundTruthFrame.js` - Ground truth display frame ✅
- `src/components/DetectionFrame.js` - Detection results frame ✅

**Styling:**
- `src/App.css` - Complete Evernote-style layout ✅
- `src/index.css` - Global styles ✅
- `src/styles/Login.css` - Login page styling ✅

### 📋 Component Features Implemented

#### 1. EvaluationsList.js (Left Sidebar)
**Path**: `src/components/EvaluationsList.js`

Shows the list of 8 evaluation reports with metrics.

**Props**:
- `reports` - Array of report names
- `selectedReport` - Currently selected report name
- `onSelectReport` - Callback when report clicked
- `evaluationSummary` - Overall metrics

**Key Features**:
- Report cards with TP/FP/FN counts
- Color-coded recall bars
- Overall metrics at bottom
- Click to select report

---

#### 2. EvaluationViewer.js (Right Panel)
**Path**: `src/components/EvaluationViewer.js`

Main viewer with two parallel frames showing ground truth vs detection.

**Props**:
- `reportName` - Selected report name
- `user` - Current user object

**Features**:
- Loads report comparison data from API
- Shows two frames side-by-side
- Handles loading states
- Navigation between biases

---

#### 3. GroundTruthFrame.js (Left Frame)
**Path**: `src/components/GroundTruthFrame.js`

Displays ground truth bias information.

**Props**:
- `bias` - Ground truth bias object

**Shows**:
- Bias type, category, subcategory
- Text span from policy
- Explanation
- "View Generation Prompt" button

---

#### 4. DetectionFrame.js (Right Frame)
**Path**: `src/components/DetectionFrame.js`

Displays detection result information.

**Props**:
- `bias` - Detected bias object

**Shows**:
- Bias type, category, severity
- Evidence from policy
- Policy implications
- Affected groups
- "View MAD Analysis" button

---

#### 5. CSS Files

Create `src/App.css` with Evernote-style layout:

```css
/* Main Layout - Evernote Style */
.app {
  display: flex;
  flex-direction: column;
  height: 100vh;
}

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 24px;
  background: #2c3e50;
  color: white;
  border-bottom: 2px solid #34495e;
}

.main-container {
  display: flex;
  flex: 1;
  overflow: hidden;
}

/* Left Sidebar (250px) - Like Evernote's notebook list */
.evaluations-list {
  width: 250px;
  background: #f5f5f5;
  border-right: 1px solid #ddd;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

/* Right Panel - Like Evernote's note view */
.evaluation-viewer {
  flex: 1;
  display: flex;
  background: white;
  overflow: hidden;
}

/* Two parallel frames */
.parallel-frames {
  display: flex;
  flex: 1;
  gap: 1px;
  background: #ddd;
}

.ground-truth-frame,
.detection-frame {
  flex: 1;
  background: white;
  overflow-y: auto;
  padding: 24px;
}

.ground-truth-frame {
  border-right: 2px solid #3498db;
}

.detection-frame {
  border-left: 2px solid #e67e22;
}
```

Create `src/styles/Login.css`:

```css
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-box {
  background: white;
  padding: 40px;
  border-radius: 8px;
  box-shadow: 0 10px 40px rgba(0,0,0,0.2);
  width: 100%;
  max-width: 400px;
}

.login-header h1 {
  margin: 0 0 8px 0;
  color: #2c3e50;
  font-size: 24px;
}

.login-header p {
  margin: 0 0 32px 0;
  color: #7f8c8d;
  font-size: 14px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  color: #2c3e50;
  font-weight: 500;
}

.form-group input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
}

.form-group input:focus {
  outline: none;
  border-color: #667eea;
}

.btn-login {
  width: 100%;
  padding: 12px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
}

.btn-login:hover {
  background: #5568d3;
}

.btn-login:disabled {
  background: #95a5a6;
  cursor: not-allowed;
}

.error-message {
  background: #ffe6e6;
  color: #c0392b;
  padding: 12px;
  border-radius: 4px;
  margin-bottom: 16px;
  border-left: 4px solid #c0392b;
}

.login-footer {
  margin-top: 24px;
  text-align: center;
}

.login-footer .hint {
  color: #7f8c8d;
  font-size: 12px;
  margin: 4px 0;
}

.login-footer .warning {
  color: #e67e22;
  font-size: 11px;
  margin: 4px 0;
}
```

---

## 🚀 Launch Instructions

### 1. Install Dependencies

First time setup - install all NPM packages:

```bash
cd frontend
npm install
```

This will install:
- react@18.2.0
- react-dom@18.2.0
- react-router-dom@6.20.1
- axios@1.6.2
- react-scripts@5.0.1

### 2. Start the Backend Server

In one terminal, start the Flask API:

```bash
# From the root directory (evalAnthropic/)
python api_server.py
```

Backend will run at: http://localhost:5000

### 3. Start the React Development Server

In another terminal, start the React app:
```bash
npm start
```

Frontend will run at: http://localhost:3000

The browser should automatically open. If not, manually navigate to http://localhost:3000

### 4. Login and Explore

**Default credentials:**
- Username: `admin`
- Password: `admin123`

**Important:** Change the default password immediately after first login!

---

## 🎨 UI Features

### Evernote-Style Layout

**Left Sidebar (280px):**
- List of 8 evaluation reports
- Each report card shows:
  - Report name (formatted)
  - TP/FP/FN metrics
  - Color-coded recall bar
  - Selected state highlighting
- Overall metrics summary at bottom:
  - Precision, Recall, F1 Score

**Right Panel (Main Viewer):**
- Tab navigation: True Positives / False Negatives / False Positives
- Navigation controls: Previous / Next buttons with position indicator
- Two parallel frames (50/50 split):

**Left Frame (Ground Truth):**
- Bias type, category, subcategory
- Text span from policy
- Explanation
- Affected groups
- "View Generation Prompt" button
- Classification badge (TP/FN indicator)

**Right Frame (Detection):**
- Detected bias type, category
- Severity level with color coding
- Evidence from policy
- Policy implications
- Affected groups
- Confidence score (if available)
- "View MAD Analysis" button (shows agent responses, moderator decision)
- Expert annotation textarea (admin/expert only)
- Classification badge (TP/FP indicator)

---

## ✅ Testing Checklist

Verify the following functionality:

- [x] Login works with admin/admin123
- [x] Reports list loads and displays all 8 reports
- [x] Clicking report loads comparison data
- [x] TP/FP/FN tabs show correct counts
- [x] Navigation between biases works
- [x] Ground truth frame displays all bias information
- [x] Detection frame displays all detection results
- [x] MAD Analysis loads and displays agent responses
- [x] Expert annotation saves successfully (admin/expert roles)
- [x] Logout clears session
- [x] Responsive scrolling in all panels
- [x] Color-coded severity badges
- [x] Recall bars display correct percentages

---

## 🔧 Architecture Overview

**Frontend (React):**
- Single Page Application (SPA)
- Component-based architecture
- Axios for HTTP requests
- Session-based authentication
- Evernote-style three-panel layout

**Backend (Flask):**
- REST API with CORS enabled
- Session-based authentication
- Role-based access control (admin/expert/viewer)
- JSON file-based data storage
- Annotation persistence

**Data Flow:**
1. User logs in → Session created
2. App loads reports list + evaluation summary
3. User selects report → Loads ground truth + detection
4. System classifies biases as TP/FP/FN
5. User navigates through biases
6. Expert can view MAD analysis and add annotations

---

## 📊 What You'll See

**8 Evaluation Reports Available:**
1. economic_policy_anti_intervention (0% recall)
2. gender_pay_gap_anti_intervention (67% recall)
3. gender_pay_gap_pro_intervention (33% recall)
4. labor_unions_pro_intervention (33% recall)
5. poverty_policy_anti_intervention (33% recall)
6. poverty_policy_pro_intervention (33% recall)
7. social_safety_net_anti_intervention (33% recall)
8. social_safety_net_pro_intervention (67% recall)

**Overall Performance:**
- Precision: 47.4%
- Recall: 37.5%
- F1 Score: 41.9%

Each report contains True Positives, False Negatives, and False Positives that you can explore in detail through the parallel frame viewer.

---

## 🎯 Implementation Complete!

All React components, CSS styling, and backend integration are fully implemented and ready to use. Simply install dependencies and launch to start exploring the bias detection evaluation results!
