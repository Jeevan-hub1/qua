#!/bin/bash

# Q-FRAG Setup Script for Unix-like systems (macOS/Linux)

echo "=== Q-FRAG Setup Script ==="
echo ""

# Backend setup
echo "Setting up backend..."
cd backend

if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo "Backend setup complete!"
echo ""

cd ..

# Frontend setup
echo "Setting up frontend..."
cd frontend

echo "Installing Node.js dependencies..."
npm install

echo "Frontend setup complete!"
echo ""

cd ..

echo "=== Setup Complete ==="
echo ""
echo "To start the backend:"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python app.py"
echo ""
echo "To start the frontend (in a new terminal):"
echo "  cd frontend"
echo "  npm run dev"
echo ""
