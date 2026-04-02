@echo off
chcp 65001 >nul
cd /d "%~dp0"
start "Server-8501" cmd /k "streamlit run app.py --server.port=8501"

echo Starting Server 2 (Port 8502)...
start "Server-8502" cmd /k "cd dat_lookup ^&^& streamlit run app.py --server.port=8502"

echo.
echo ========================================
echo    Both servers started!
echo.
echo    Main page:    http://localhost:8501
echo    DAT lookup:   http://localhost:8502
echo ========================================
echo.
pause
