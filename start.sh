#!/bin/bash

# Future Wallet - Quick Start Script

echo "================================"
echo "Future Wallet - Starting Services"
echo "================================"

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo "Error: Python is not installed"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "Error: Node.js is not installed"
    exit 1
fi

echo ""
echo "Installing backend dependencies..."
cd backend
pip install -r requirements.txt
pip install -e ..

echo ""
echo "Installing frontend dependencies..."
cd ../frontend
npm install

echo ""
echo "================================"
echo "Starting Backend Server..."
echo "================================"
cd ../backend
python main.py &
BACKEND_PID=$!

echo "Backend running on http://localhost:8000 (PID: $BACKEND_PID)"

echo ""
echo "================================"
echo "Starting Frontend Server..."
echo "================================"
cd ../frontend
npm run dev &
FRONTEND_PID=$!

echo "Frontend running on http://localhost:3000 (PID: $FRONTEND_PID)"

echo ""
echo "================================"
echo "Services Started Successfully!"
echo "================================"
echo "Backend:  http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for user interrupt
trap "echo 'Stopping services...'; kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
