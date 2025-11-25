@echo off
REM Quick Test - Automated Evaluation
REM Runs 2 report test automatically

echo.
echo ======================================================================
echo QUICK TEST - Automated Bias Detection Evaluation
echo ======================================================================
echo.
echo This will run a quick test with 2 reports
echo Time: 5-10 minutes
echo Cost: ~$10-20
echo.

cd /d "%~dp0"
venv\Scripts\python.exe quick_start.py

echo.
echo Press any key to exit...
pause > nul
