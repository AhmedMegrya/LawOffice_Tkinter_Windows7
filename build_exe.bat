@echo off
chcp 65001 > nul
echo ============================================
echo  بناء نظام ادارة مكتب المحاماة - EXE
echo ============================================
echo.

REM Install dependencies
echo [1] تثبيت المتطلبات...
pip install -r requirements.txt
echo.

REM Clean previous build
echo [2] تنظيف بناء سابق...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
if exist LawOfficeSystem.spec del LawOfficeSystem.spec
echo.

REM Build EXE
echo [3] بناء EXE باستخدام PyInstaller...
pyinstaller --onedir --windowed --name LawOfficeSystem ^
  --add-data "ui;ui" ^
  --add-data "assets;assets" ^
  --hidden-import tkinter ^
  --hidden-import tkinter.ttk ^
  --hidden-import sqlite3 ^
  main.py

echo.
echo [4] نسخ الملفات الإضافية...
if not exist "dist\LawOfficeSystem\Archive" mkdir "dist\LawOfficeSystem\Archive"
if not exist "dist\LawOfficeSystem\Backups" mkdir "dist\LawOfficeSystem\Backups"
if exist "README_تشغيل.txt" copy "README_تشغيل.txt" "dist\LawOfficeSystem\"

echo.
echo ============================================
echo  تم بناء EXE بنجاح!
echo  الملفات في: dist\LawOfficeSystem\
echo  شغّل: dist\LawOfficeSystem\LawOfficeSystem.exe
echo ============================================
pause
