@echo off
REM Windows batch file for linting

echo Running code linting...

echo Running flake8...
flake8 src/

if %ERRORLEVEL% NEQ 0 (
    echo Flake8 found issues!
) else (
    echo Flake8 passed!
)

echo.
echo Running mypy...
mypy src/

if %ERRORLEVEL% NEQ 0 (
    echo MyPy found issues!
) else (
    echo MyPy passed!
)

echo Linting completed!
