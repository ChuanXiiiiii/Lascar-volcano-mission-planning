#!/bin/bash
# Quick test script for Lascar Volcano Mission Planning

echo "=========================================="
echo "Lascar Mission Planning - Quick Test"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment not found."
    echo "   Creating virtual environment..."
    python3 -m venv venv
    echo "   ✓ Virtual environment created"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install requirements if needed
echo "Checking dependencies..."
pip install -q -r requirements.txt

echo ""
echo "Running installation verification..."
echo ""
python3 verify_installation.py

echo ""
echo "=========================================="
echo "Quick Test Complete!"
echo "=========================================="
echo ""
echo "To run the algorithms manually:"
echo "  1. Arc Scanning:"
echo "     cd src/arc_scanning && python arc_scanning_planner.py"
echo ""
echo "  2. Layered Spiral:"
echo "     cd src/layered_spiral && python layered_spiral_planner.py"
echo ""
