@echo off
echo ========================================
echo  AI Data Analyst Platform
echo  http://localhost:8501
echo ========================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Run: python -m venv .venv
    echo Then: .venv\Scripts\pip.exe install -r requirements.txt
    pause
    exit /b 1
)

call .venv\Scripts\activate.bat
echo Starting on http://localhost:8501 ...
streamlit run app.py --server.port 8501 --server.headless true
pause
