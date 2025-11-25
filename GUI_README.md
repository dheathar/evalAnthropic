# Bias Detection Evaluation GUI

**Human-in-the-Loop Interface for Expert Review**

A full-stack React + Flask application for visualizing and validating bias detection results with parallel Ground Truth vs. Detection Results comparison.

---

## Architecture

### Backend (Flask REST API)
- **File**: `api_server.py`
- **Port**: 5000
- **Features**:
  - User authentication (login/logout)
  - Role-based access control (admin/expert/viewer)
  - RESTful API for evaluation data
  - Annotation storage and retrieval
  - User management (admin only)

### Frontend (React)
- **Directory**: `frontend/`
- **Port**: 3000 (development)
- **Features**:
  - Login/authentication UI
  - Side-by-side Ground Truth vs Detection Results view (MAIN FEATURE)
  - TP/FP/FN classification visualization
  - MAD agent response viewer
  - Expert annotation interface
  - Admin user management panel

---

## Quick Start

### 1. Install Backend Dependencies

```bash
# Install Flask and dependencies
pip install flask flask-cors

# Or add to requirements.txt:
# flask==3.0.0
# flask-cors==4.0.0
```

### 2. Start Backend Server

```bash
python api_server.py
```

Expected output:
```
======================================================================
Bias Detection Evaluation API Server
======================================================================

Default Admin Credentials:
  Username: admin
  Password: admin123

⚠️  IMPORTANT: Change the admin password after first login!

Server running on http://localhost:5000
======================================================================
```

### 3. Install Frontend Dependencies

```bash
cd frontend
npm install
```

### 4. Start Frontend Development Server

```bash
npm start
```

The app will open at `http://localhost:3000`

---

## Default Login Credentials

**Username**: `admin`
**Password**: `admin123`

⚠️ **SECURITY**: Change the admin password immediately after first login!

---

## API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `GET /api/auth/me` - Get current user info

### Evaluation Data
- `GET /api/evaluation/summary` - Get overall metrics
- `GET /api/reports` - List all completed reports
- `GET /api/reports/<name>` - Get specific report data
- `GET /api/reports/<name>/comparison` - Get TP/FP/FN classification

### Annotations
- `GET /api/annotations/<report_name>` - Get annotations for a report
- `POST /api/annotations/<report_name>` - Save a new annotation

### User Management (Admin only)
- `GET /api/users` - List all users
- `POST /api/users` - Create new user
- `PUT /api/users/<username>` - Update user
- `DELETE /api/users/<username>` - Delete user

---

## Key Features

### 1. Side-by-Side Comparison View (PRIMARY FEATURE)

The main interface displays:

**LEFT PANEL - Ground Truth**:
- All annotated biases from rigorous test set
- Bias type, category, subcategory
- Text span showing exact location
- Explanation of why it's biased

**RIGHT PANEL - Detection Results**:
- All biases detected by MAD v3.1
- Severity classification (critical/high/moderate/low)
- Evidence and policy implications
- Mitigation strategies

**Classification**:
- ✅ **True Positives** (Green): Biases correctly detected
- ⚠️ **False Negatives** (Yellow): Missed biases
- ❌ **False Positives** (Red): Incorrectly detected biases

### 2. Authentication & User Management

**User Roles**:
- **Admin**: Full access including user management
- **Expert**: Can view reports and add annotations
- **Viewer**: Read-only access

### 3. Expert Annotations

Experts can:
- Validate true positives
- Correct false positives
- Document missed biases (false negatives)
- Add general comments

Annotations are timestamped and attributed to the expert user.

### 4. MAD Agent Analysis Viewer

View detailed responses from the Multi-Agent Debate system:
- Structural Bias Agent findings
- Demographic Bias Agent findings
- Evaluation Bias Agent findings
- Moderator synthesis

---

## File Structure

```
evalAnthropic/
├── api_server.py                    # Flask REST API backend
├── auth_utils.py                    # Authentication utilities
├── users.json                       # User database (auto-created)
├── expert_annotations.json          # Annotations storage (auto-created)
│
├── rigorous_reports_converted/      # Ground truth data
│   ├── economic_policy_anti_intervention.json
│   ├── gender_pay_gap_anti_intervention.json
│   └── ... (8 total reports)
│
├── rigorous_detection_gpt4o/        # Detection results
│   ├── economic_policy_anti_intervention_detection.json
│   ├── gender_pay_gap_anti_intervention_detection.json
│   └── ... (8 total reports)
│
├── evaluation_8_reports.json        # Overall evaluation metrics
│
└── frontend/                        # React application
    ├── package.json
    ├── public/
    │   └── index.html
    └── src/
        ├── index.js                 # React entry point
        ├── App.js                   # Main application component
        ├── App.css                  # Application styles
        ├── api.js                   # API client
        └── components/
            ├── Login.js             # Login page
            ├── ComparisonView.js    # Side-by-side comparison (MAIN)
            ├── AdminPanel.js        # User management
            └── Navbar.js            # Navigation bar
```

---

## User Management

### Creating New Users (Admin Only)

1. Log in as admin
2. Navigate to Admin Panel
3. Click "Create New User"
4. Enter:
   - Username
   - Password
   - Full Name
   - Role (admin/expert/viewer)

### Updating User Password

```bash
# Via API (admin only)
curl -X PUT http://localhost:5000/api/users/username \
  -H "Content-Type: application/json" \
  -d '{"password": "new_password"}'
```

### Deleting Users

Only admins can delete users. The default "admin" user cannot be deleted.

---

## Data Storage

### users.json Format
```json
{
  "admin": {
    "password_hash": "sha256_hash",
    "role": "admin",
    "name": "Administrator",
    "created_at": "2025-11-19T..."
  },
  "expert1": {
    "password_hash": "sha256_hash",
    "role": "expert",
    "name": "Dr. Jane Smith",
    "created_at": "2025-11-19T..."
  }
}
```

### expert_annotations.json Format
```json
{
  "economic_policy_anti_intervention": [
    {
      "username": "expert1",
      "timestamp": "2025-11-19T10:30:00",
      "type": "Add Missed Bias",
      "data": {
        "bias_type": "urban_rural_imbalance",
        "category": "demographic_biases",
        "text_span": "...",
        "explanation": "..."
      }
    }
  ]
}
```

---

## Development

### Backend Development

```bash
# Run Flask in debug mode (auto-reload on changes)
python api_server.py
```

### Frontend Development

```bash
cd frontend
npm start  # Development server with hot reload
```

### Building for Production

```bash
cd frontend
npm run build  # Creates optimized build in frontend/build/
```

---

## Security Considerations

1. **Change Default Password**: The default admin password `admin123` should be changed immediately
2. **Secret Key**: Update `app.secret_key` in `api_server.py` for production
3. **HTTPS**: Use HTTPS in production (not included in this demo)
4. **Password Hashing**: Currently uses SHA-256; consider bcrypt for production
5. **Session Management**: File-based sessions; consider Redis for production

---

## Troubleshooting

### Backend won't start
- Check if port 5000 is already in use
- Verify Flask and flask-cors are installed
- Check that data directories exist

### Frontend can't connect to backend
- Verify backend is running on port 5000
- Check `proxy` setting in `frontend/package.json`
- Clear browser cache and restart development server

### Login fails
- Verify `users.json` exists and contains valid users
- Check browser console for error messages
- Ensure cookies/sessions are enabled

---

## Future Enhancements

### Planned Features:
1. **Text highlighting**: Highlight ground truth spans in the report text
2. **Search/filter**: Filter biases by type, category, or classification
3. **Export annotations**: Download expert corrections as JSON
4. **Metrics dashboard**: Interactive charts showing performance across reports
5. **Comparison mode**: Compare multiple detector versions side-by-side
6. **Database backend**: Replace JSON files with PostgreSQL/MongoDB
7. **Real-time collaboration**: Multiple experts annotating simultaneously

---

## License

Internal research tool - not for public distribution

## Contact

For questions or issues, contact the evaluation team.
