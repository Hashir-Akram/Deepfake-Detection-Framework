#!/bin/bash
# Quick Start Script for Deepfake Detection Framework (Linux/Mac)

echo "========================================"
echo "Deepfake Detection Framework - Quick Start"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo ""

# Check if dependencies are installed
echo "Checking dependencies..."
python -c "import torch" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Installing dependencies... This may take a few minutes..."
    pip install --upgrade pip
    pip install -r requirements.txt
    echo ""
    echo "Dependencies installed!"
    echo ""
else
    echo "Dependencies already installed."
    echo ""
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env configuration file..."
    cp .env.example .env
    echo ""
    echo "IMPORTANT: Edit .env file to add your Longcat AI API key if you have one"
    echo ""
fi

# Show menu
while true; do
    echo "========================================"
    echo "What would you like to do?"
    echo "========================================"
    echo "1. Run Web Interface (Gradio)"
    echo "2. Run API Server (Flask)"
    echo "3. Run Test Script"
    echo "4. Exit"
    echo ""
    
    read -p "Enter your choice (1-4): " choice
    
    case $choice in
        1)
            echo ""
            echo "Starting Web Interface..."
            echo "Open your browser at: http://localhost:7860"
            echo "Press Ctrl+C to stop"
            echo ""
            python web_interface.py
            break
            ;;
        2)
            echo ""
            echo "Starting API Server..."
            echo "API will be available at: http://localhost:5000"
            echo "Press Ctrl+C to stop"
            echo ""
            python app.py
            break
            ;;
        3)
            echo ""
            echo "Running test script..."
            echo ""
            python test_detector.py
            echo ""
            read -p "Press Enter to continue..."
            ;;
        4)
            echo ""
            echo "Thank you for using Deepfake Detection Framework!"
            exit 0
            ;;
        *)
            echo "Invalid choice. Please try again."
            echo ""
            ;;
    esac
done
