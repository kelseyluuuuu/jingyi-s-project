@echo off
echo 🚀 Installing Q&A Pipeline Dependencies
echo ========================================

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python not found. Please install Python 3.8+ first.
    pause
    exit /b 1
)

echo ✓ Python found: 
python --version

REM Create virtual environment
echo.
echo 📦 Creating virtual environment...
python -m venv qa_env
call qa_env\Scripts\activate.bat

echo ✓ Virtual environment created and activated
echo 💡 To activate later, run: qa_env\Scripts\activate.bat

REM Install dependencies
echo.
echo 📚 Installing dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

REM Test installation
echo.
echo 🧪 Testing installation...
python simple_test.py

echo.
echo 🎉 Installation complete!
echo.
echo 📖 Next steps:
echo    1. Activate virtual environment: qa_env\Scripts\activate.bat
echo    2. Test the pipeline: python test_pipeline.py
echo    3. Run with your documents: python main.py your_document.pdf
echo.
echo 💡 To deactivate virtual environment, run: deactivate
pause

