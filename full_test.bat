@echo off
REM Full Evaluation - Complete Test with All Topics
REM Runs 10 reports (5 topics × 2 stances)

echo.
echo ======================================================================
echo FULL EVALUATION - All Topics Test
echo ======================================================================
echo.
echo This will run the complete evaluation:
echo   - 10 synthetic biased reports (5 topics)
echo   - Bias detection on all reports
echo   - Accuracy evaluation
echo   - 5 visualization charts
echo.
echo Time: 25-35 minutes
echo Cost: ~$35-70
echo.
echo Press Ctrl+C to cancel, or
pause

cd /d "%~dp0"
venv\Scripts\python.exe run_full_evaluation.py

echo.
echo Press any key to exit...
pause > nul
