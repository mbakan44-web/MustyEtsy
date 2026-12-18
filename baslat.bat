@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Etsy Dijital Urun Istihbarat Sistemi baslatiliyor...
.venv\Scripts\python.exe main.py
echo.
echo Islem tamamlandi. Raporunuz "raporlar" klasorune kaydedildi.
pause
