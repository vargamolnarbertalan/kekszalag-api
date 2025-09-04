@echo off
REM Windows batch file for development setup

echo Setting up Kékszalag API Parser development environment...

REM Install all dependencies including dev tools
pip install -r requirements.txt

if %ERRORLEVEL% NEQ 0 (
    echo Failed to install dependencies!
    exit /b 1
)

REM Install Playwright browsers
python -m playwright install --with-deps

if %ERRORLEVEL% NEQ 0 (
    echo Failed to install Playwright browsers!
    exit /b 1
)

REM Create necessary directories
if not exist logs mkdir logs
if not exist tests mkdir tests

echo Development environment setup complete!
echo.
echo Available commands:
echo   run.bat        - Run the application
echo   build.bat      - Build executable
echo   format.bat     - Format code with black
echo   lint.bat       - Run linting
echo   test.bat       - Run tests
echo.
echo You can also run directly with: python main.py
