@echo off
TITLE EcoDistrict - Autonomous Urban Planning Swarm
echo ==============================================================================
echo   EcoDistrict: Autonomous Urban Zoning and Sustainable District Design Swarm
echo   SDG 11 (Sustainable Cities) and SDG 13 (Climate Action)
echo ==============================================================================
echo.

cd /d "%~dp0"

IF EXIST "venv\Scripts\activate.bat" (
    echo [1/3] Activating Python Virtual Environment...
    call venv\Scripts\activate.bat
) ELSE (
    echo [1/3] Using System Python Environment...
)

echo [2/3] Checking dependencies...
python -m pip install -r backend\requirements.txt --quiet

echo [3/3] Initializing Database and Starting FastAPI Server on http://127.0.0.1:8080 ...
echo.
echo Application will be available at:
echo   - Web Command Center: http://127.0.0.1:8000
echo   - Interactive API Docs: http://127.0.0.1:8000/docs
echo.

python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload

pause
