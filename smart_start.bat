@echo off
echo ========================================
echo  AI Data Analyst Platform
echo  http://localhost:8501
echo ========================================
echo.

if not exist ".venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Run: python -m venv .venv
    pause
    exit /b 1
)

call .venv\Scripts\activate.bat

echo Checking requirements...
.venv\Scripts\python.exe -c "import streamlit, pandas, plotly" 2>nul
if %errorlevel% neq 0 (
    echo Installing requirements...
    .venv\Scripts\pip.exe install -r requirements.txt --quiet
)

echo Starting on http://localhost:8501 ...
echo.
streamlit run app.py --server.port 8501 --server.headless true
pause
