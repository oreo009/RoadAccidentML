@echo off
REM Windows Batch Script to fix and start the accident-risk backend

echo.
echo ========================================
echo  Accident Risk API - Setup Helper
echo ========================================
echo.

REM Change to backend directory
cd backend
if errorlevel 1 (
    echo Error: Could not find backend directory
    echo Please run this from the accident-risk-ai root directory
    pause
    exit /b 1
)

REM Check if venv exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Error creating venv. Ensure Python 3.9+ is installed
        pause
        exit /b 1
    )
)

REM Activate venv
echo Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo Error activating venv
    pause
    exit /b 1
)

REM Upgrade pip
echo.
echo Upgrading pip...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo Warning: pip upgrade had issues, continuing anyway...
)

REM Clear pip cache
echo.
echo Clearing pip cache...
python -m pip cache purge

REM Install/reinstall requirements
echo.
echo Installing dependencies (this may take 2-5 minutes)...
echo Using pre-built wheels for faster installation...
python -m pip install -r requirements.txt --prefer-binary --no-cache-dir
if errorlevel 1 (
    echo.
    echo !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    echo ERROR: Dependency installation failed
    echo !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    echo.
    echo Possible solutions:
    echo 1. Try running fix_installation.py:
    echo    python fix_installation.py
    echo.
    echo 2. Use Python 3.11 or 3.12 instead of 3.14:
    echo    python3.11 -m venv venv3.11
    echo    venv3.11\Scripts\activate
    echo    pip install -r requirements.txt
    echo.
    echo 3. Check TROUBLESHOOTING.md for more solutions
    echo.
    pause
    exit /b 1
)

REM Verify installation
echo.
echo Verifying installation...
python verify_setup.py
if errorlevel 1 (
    echo Warning: Some verification checks failed
)

REM Start the server
echo.
echo ========================================
echo  Starting Backend Server
echo ========================================
echo.
echo Server will run at: http://localhost:5000
echo API Documentation: http://localhost:5000/api/docs
echo.
echo Press Ctrl+C to stop the server
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 5000

pause
