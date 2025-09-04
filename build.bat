@echo off
REM Windows batch file for building the Kékszalag API Parser

echo Building Kékszalag API Parser...

REM Clean previous builds
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist *.egg-info rmdir /s /q *.egg-info

REM Build with PyInstaller
pyinstaller kekszalagApi.spec

if %ERRORLEVEL% EQU 0 (
    echo Build completed successfully!
    echo Executable created in dist\kekszalagApi.exe
) else (
    echo Build failed!
    exit /b 1
)
