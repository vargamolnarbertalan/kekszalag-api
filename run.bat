@echo off
REM Windows batch file for running the application

echo Starting Kékszalag API Parser...

REM Create logs directory if it doesn't exist
if not exist logs mkdir logs

REM Run the application
python main.py

pause
