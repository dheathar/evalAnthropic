# Migration Guide - Bias Detection Evaluation System

## Quick Setup on New Machine

### 1. Prerequisites
- Python 3.10 or higher
- Git (if cloning from repository)

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r current_requirements.txt
```

### 4. Verify Installation
```bash
python -c "import flask, openai, anthropic, pydantic; print('All dependencies OK!')"
```

### 5. Start the Evaluation GUI Backend
```bash
python api_server.py
```

Server will start on http://localhost:5000

### 6. Default Login
- Username: `admin`
- Password: `admin123`
- ⚠️ **CHANGE PASSWORD IMMEDIATELY!**

---

## Files Included

### Core System
- `api_server.py` - Flask REST API backend
- `auth_utils.py` - Authentication system
- `eval_schema_config.json` - Format configuration

### Evaluation Data
- `rigorous_reports_converted/` - Ground truth (8 reports)
- `rigorous_detection_gpt4o/` - Detection results (8 reports)
- `evaluation_8_reports.json` - Metrics summary

### Bias Detection
- `bias_detector_v3.1.py` - MAD detection system
- `run_detection_pydantic.py` - Detection runner
- `bias_taxonomy.py` - Taxonomy reference

### Report Generation
- `generate_rigorous_reports.py` - Ground truth generator
- `convert_rigorous_reports.py` - Format converter

### Evaluation Scripts
- `evaluate_8_reports.py` - Metrics calculator

### Documentation
- `FINAL_EVALUATION_REPORT.md` - Results (41.9% F1)
- `QUICK_START_GUI.md` - GUI specification
- `GUI_FINAL_SPEC.md` - Technical details
- `MIGRATION_GUIDE.md` - This file

---

## Environment Variables (Optional)

Create `.env` file for API keys:

```env
# Azure OpenAI
AZURE_OPENAI_API_KEY=your_key_here
AZURE_OPENAI_ENDPOINT=https://your-endpoint.openai.azure.com/
AZURE_OPENAI_API_VERSION=2025-01-01-preview

# Anthropic (optional)
ANTHROPIC_API_KEY=your_key_here

# Flask
FLASK_SECRET_KEY=change-this-to-random-string
```

---

## Troubleshooting

### Port 5000 Already in Use
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:5000 | xargs kill -9
```

### Import Errors
```bash
# Reinstall dependencies
pip install --force-reinstall -r current_requirements.txt
```

### Permission Errors (users.json)
```bash
# Check file permissions
# Ensure api_server.py has write access to current directory
```

---

## What's Included in current_requirements.txt

**Core Dependencies:**
- flask==3.1.2 (Web framework)
- flask-cors==6.0.1 (CORS support)
- openai==2.8.1 (Azure OpenAI)
- anthropic==0.73.0 (Claude)
- pydantic==2.12.4 (Validation)

**Data Processing:**
- pandas==2.3.3
- numpy==2.3.5
- scikit-learn==1.7.2

**AI/ML Libraries:**
- transformers==4.57.1
- torch==2.9.1
- sentence-transformers==5.1.2

**Utilities:**
- requests==2.32.5
- tqdm==4.67.1

---

## Testing the System

### 1. Test Backend API
```bash
python api_server.py

# In another terminal:
curl http://localhost:5000/api/health
# Should return: {"status": "healthy"}
```

### 2. Test Authentication
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### 3. Test Data Access
```bash
curl http://localhost:5000/api/reports
```

---

## Next Steps After Migration

1. ✅ Verify all files transferred
2. ✅ Install dependencies
3. ✅ Start API server
4. ✅ Test login
5. ✅ Change admin password
6. 📋 Create expert user accounts
7. 📋 Deploy React frontend (when ready)
8. 📋 Configure production settings (HTTPS, etc.)

---

## Contact

For issues or questions, refer to the documentation files or contact the evaluation team.
