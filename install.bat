@echo off
REM Windows batch file for installing dependencies

echo Installing Kékszalag API Parser dependencies...

REM Install Python dependencies
pip install -r requirements.txt

if %ERRORLEVEL% NEQ 0 (
    echo Failed to install Python dependencies!
    exit /b 1
)

REM Install Playwright browsers
python -m playwright install --with-deps

if %ERRORLEVEL% NEQ 0 (
    echo Failed to install Playwright browsers!
    exit /b 1
)

echo Installation completed successfully!
echo You can now run the application with: python main.py
