@echo off
echo Building HexSerialGen...
uv run python -m PyInstaller --noconfirm --onedir --windowed --name "HexSerialGen" --collect-all customtkinter main.py
echo Build complete. executable is in dist\HexSerialGen\HexSerialGen.exe
pause
