#!/bin/bash

echo "🚀 Installing Q&A Pipeline Dependencies"
echo "========================================"

# Check if Python 3 is available
if command -v python3 &> /dev/null; then
    echo "✓ Python 3 found: $(python3 --version)"
else
    echo "❌ Python 3 not found. Please install Python 3.8+ first."
    exit 1
fi

# Check if pip is available
if command -v pip3 &> /dev/null; then
    echo "✓ pip3 found"
    PIP_CMD="pip3"
elif command -v pip &> /dev/null; then
    echo "✓ pip found"
    PIP_CMD="pip"
else
    echo "❌ pip not found. Please install pip first."
    exit 1
fi

# Create virtual environment (optional but recommended)
echo ""
echo "📦 Creating virtual environment..."
python3 -m venv qa_env
source qa_env/bin/activate

echo "✓ Virtual environment created and activated"
echo "💡 To activate later, run: source qa_env/bin/activate"

# Install dependencies
echo ""
echo "📚 Installing dependencies..."
$PIP_CMD install --upgrade pip
$PIP_CMD install -r requirements.txt

# Test installation
echo ""
echo "🧪 Testing installation..."
python3 simple_test.py

echo ""
echo "🎉 Installation complete!"
echo ""
echo "📖 Next steps:"
echo "   1. Activate virtual environment: source qa_env/bin/activate"
echo "   2. Test the pipeline: python3 test_pipeline.py"
echo "   3. Run with your documents: python3 main.py your_document.pdf"
echo ""
echo "💡 To deactivate virtual environment, run: deactivate"

