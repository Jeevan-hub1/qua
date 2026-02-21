@echo off
REM Q-FRAG Setup Script for Windows

echo === Q-FRAG Setup Script ===
echo.

REM Backend setup
echo Setting up backend...
cd backend

if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
pip install -r requirements.txt

echo Backend setup complete!
echo.

cd ..

REM Frontend setup
echo Setting up frontend...
cd frontend

echo Installing Node.js dependencies...
call npm install

echo Frontend setup complete!
echo.

cd ..

echo === Setup Complete ===
echo.
echo To start the backend:
echo   cd backend
echo   venv\Scripts\activate
echo   python app.py
echo.
echo To start the frontend (in a new terminal):
echo   cd frontend
echo   npm run dev
echo.

pause
