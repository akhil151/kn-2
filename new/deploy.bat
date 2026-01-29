@echo off
REM Deployment Script for Impact Tracker (Windows)
REM Run this script to deploy both backend and frontend

echo 🚀 Starting Impact Tracker Deployment...

REM Backend setup
echo 📦 Setting up backend...
cd backend

REM Install Python dependencies
echo Installing Python dependencies...
pip install -r requirements.txt

REM Check environment file
if not exist .env (
    echo ⚠️  No .env file found. Copying from .env.example...
    copy .env.example .env
    echo 📝 Please edit backend\.env with your configuration
)

REM Start backend
echo 🔥 Starting backend server...
start /B python main.py

REM Wait for backend to start
timeout /t 5 /nobreak

REM Frontend setup
echo 📦 Setting up frontend...
cd ../frontend

REM Install Node dependencies
echo Installing Node.js dependencies...
npm install

REM Check environment file
if not exist .env (
    echo ⚠️  No .env file found. Copying from .env.example...
    copy .env.example .env
)

REM Start frontend
echo 🔥 Starting frontend development server...
start /B npm run dev

echo ✅ Deployment complete!
echo.
echo 🌐 Frontend: http://localhost:5173
echo 🔧 Backend: http://localhost:8001
echo 📚 API Docs: http://localhost:8001/docs
echo.
echo Manual testing checklist:
echo 1. Visit http://localhost:5173
echo 2. Test signup/login
echo 3. Test manual input calculation
echo 4. Test PDF upload
echo 5. Test action commitments
echo 6. Test all pages work

pause