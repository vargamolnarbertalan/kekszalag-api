@echo off
REM Windows batch file for running tests

echo Running tests...

REM Create logs directory if it doesn't exist
if not exist logs mkdir logs

REM Run tests
pytest tests/ -v

if %ERRORLEVEL% EQU 0 (
    echo All tests passed!
) else (
    echo Some tests failed!
    exit /b 1
)
