
@echo off
title TETRIS v1.2.1

python -c "import cryptography" 2>nul

if errorlevel 1 (
    echo Installing encryption dependency...
    python -m pip install cryptography
)

python main.py

pause
