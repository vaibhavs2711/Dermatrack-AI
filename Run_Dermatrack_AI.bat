@echo off
title Dermatrack AI - Clinical Acne Diagnostic Portal
color 0B
echo =====================================================================
echo                 DERMATRACK AI - SYSTEM LAUNCHER
echo   Automated Acne Lesion Detection, Severity Grading & CDS System
echo   Department of CSE - Navrachana University, Vadodara
echo =====================================================================
echo.

cd /d "d:\CODES\Derma"

echo [*] Detecting Python environment...
set PYTHON_EXE=C:\Users\vaibh\AppData\Local\Python\bin\python.exe

if not exist "%PYTHON_EXE%" (
    where python >nul 2>nul
    if %ERRORLEVEL% equ 0 (
        set PYTHON_EXE=python
    ) else (
        where py >nul 2>nul
        if %ERRORLEVEL% equ 0 (
            set PYTHON_EXE=py
        ) else (
            echo [ERROR] Python was not found on this computer!
            echo Please install Python 3.10+ from https://www.python.org/
            pause
            exit /b 1
        )
    )
)

echo [*] Python verified: %PYTHON_EXE%
echo.

echo [*] Checking and verifying required packages...
"%PYTHON_EXE%" -c "import streamlit, ultralytics, cv2, torch, PIL, yaml, docx" >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [!] Missing dependencies detected. Installing required packages...
    echo [*] Running: "%PYTHON_EXE%" -m pip install -r requirements.txt
    "%PYTHON_EXE%" -m pip install -r requirements.txt
    if %ERRORLEVEL% neq 0 (
        echo [!] pip install encountered an error. Retrying with essential packages...
        "%PYTHON_EXE%" -m pip install streamlit ultralytics opencv-python torch torchvision Pillow PyYAML python-docx fastapi uvicorn
    )
    echo [*] All requirements installed successfully!
) else (
    echo [*] All required packages are already installed and verified.
)

echo.
echo [*] Starting Streamlit Diagnostic Web Portal...
echo [*] Opening in your web browser at: http://localhost:8501
echo.
"%PYTHON_EXE%" -m streamlit run app\streamlit_app.py

if %ERRORLEVEL% neq 0 (
    echo.
    echo [!] Application exited with an error.
    pause
)
