#!/bin/bash

# Deployment Script for Impact Tracker
# Run this script to deploy both backend and frontend

echo "🚀 Starting Impact Tracker Deployment..."

# Backend setup
echo "📦 Setting up backend..."
cd backend

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Check environment file
if [ ! -f .env ]; then
    echo "⚠️  No .env file found. Copying from .env.example..."
    cp .env.example .env
    echo "📝 Please edit backend/.env with your configuration"
fi

# Start backend in background
echo "🔥 Starting backend server..."
python main.py &
BACKEND_PID=$!
echo "Backend running on PID $BACKEND_PID"

# Wait for backend to start
sleep 5

# Frontend setup
echo "📦 Setting up frontend..."
cd ../frontend

# Install Node dependencies
echo "Installing Node.js dependencies..."
npm install

# Check environment file
if [ ! -f .env ]; then
    echo "⚠️  No .env file found. Copying from .env.example..."
    cp .env.example .env
fi

# Start frontend
echo "🔥 Starting frontend development server..."
npm run dev &
FRONTEND_PID=$!

echo "✅ Deployment complete!"
echo ""
echo "🌐 Frontend: http://localhost:5173"
echo "🔧 Backend: http://localhost:8001"
echo "📚 API Docs: http://localhost:8001/docs"
echo ""
echo "To stop servers:"
echo "kill $BACKEND_PID $FRONTEND_PID"
echo ""
echo "🔍 View logs:"
echo "Backend PID: $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"

# Keep script running
wait