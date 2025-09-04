@echo off
REM Windows batch file for code formatting

echo Formatting code with black...

black src/

if %ERRORLEVEL% EQU 0 (
    echo Code formatting completed successfully!
) else (
    echo Code formatting failed!
    exit /b 1
)
