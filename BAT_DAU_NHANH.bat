@echo off
chcp 65001 >nul
title Khoi dong may chu Streamlit - Huong dan tu dong
color 0A

echo.
echo ========================================
echo   HUONG DAN TU DONG - BAT DAU NHANH
echo ========================================
echo.
echo Buoc 1: Dang kiem tra Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [LOI] Python chua duoc cai dat!
    echo Vui long cai dat Python tu: https://www.python.org/downloads/
    pause
    exit
) else (
    echo [OK] Python da duoc cai dat
)

echo.
echo Buoc 2: Dang kiem tra Streamlit...
streamlit --version >nul 2>&1
if errorlevel 1 (
    echo [CANH BAO] Streamlit chua duoc cai dat
    echo Dang cai dat Streamlit...
    pip install streamlit
) else (
    echo [OK] Streamlit da duoc cai dat
)

echo.
echo Buoc 3: Dang tim dia chi IP...
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4"') do (
    set IP=%%a
    goto :found
)
:found
set IP=%IP:~1%

echo [OK] Dia chi IP: %IP%
echo.

echo ========================================
echo   THONG TIN KET NOI
echo ========================================
echo.
echo Tren may chu nay:
echo   http://localhost:8501
echo.
echo Tren may khac (cung mang):
echo   http://%IP%:8501
echo.
echo ========================================
echo.
echo Buoc 4: Can mo Firewall!
echo.
echo [QUAN TRONG] Neu chua mo Firewall, lam theo:
echo   1. Nhan Windows + R
echo   2. Nhap: firewall.cpl
echo   3. Click "Allow an app through firewall"
echo   4. Tim va tick vao "Python"
echo   5. Click OK
echo.
echo Hoac chay file: "Mo_Firewall.bat" (neu co)
echo.
pause

echo.
echo Buoc 5: Dang khoi dong server...
echo.
echo [LUU Y] Cua so nay phai luon mo de server chay!
echo Nhan Ctrl+C de dung server.
echo.
echo ========================================
echo.

REM Chạy Streamlit với host 0.0.0.0
streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port 8501

pause
