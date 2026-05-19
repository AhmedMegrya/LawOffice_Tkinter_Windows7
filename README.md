# LawOffice_Tkinter_Windows7

## Law Office Management System
### مكتب المستشار/ أحمد شعبان مجرية للمحاماة والاستشارات القانونية

A lightweight desktop application built with **Python 3.8 + Tkinter + SQLite** for managing a law office.

Designed to be compatible with **Windows 7 64-bit** — no Qt, no heavy dependencies.

---

## Features

- 🔐 Login System (admin/admin123)
- 🏠 Dashboard with statistics
- 👥 Client Management
- ⚖️ Case Management (with auto-archive folder)
- 📅 Session Scheduling
- 💰 Fees & Payments tracking
- 📉 Expenses tracking
- 📜 Powers of Attorney
- 🗂️ Electronic Archive
- 💾 Backup System

---

## Requirements

```
Python 3.8
Tkinter (built-in)
SQLite3 (built-in)
reportlab==3.6.13
Pillow==9.5.0
pyinstaller==5.13.2
```

---

## How to Run

### Method 1 — Python
```bash
pip install -r requirements.txt
python main.py
```

### Method 2 — Build EXE (Windows)
```bash
build_exe.bat
```
Then run: `dist\LawOfficeSystem\LawOfficeSystem.exe`

---

## Default Login
- **Username:** admin
- **Password:** admin123

---

## Project Structure

```
LawOffice_Tkinter_Windows7/
├── main.py              # Entry point + Login + Main window
├── database.py          # SQLite database layer
├── auth.py              # Authentication
├── ui/
│   ├── dashboard.py
│   ├── clients.py
│   ├── cases.py
│   ├── sessions.py
│   ├── fees.py
│   ├── expenses.py
│   ├── powers.py
│   ├── archive.py
│   └── backup.py
├── assets/              # Logo, icons
├── Archive/             # Case folders (auto-created)
├── Backups/             # Backup copies
├── requirements.txt
├── build_exe.bat
└── .github/workflows/build-windows-exe.yml
```

---

## GitHub Actions

The workflow at `.github/workflows/build-windows-exe.yml` automatically:
1. Sets up Python 3.8 on windows-latest
2. Installs requirements
3. Builds EXE with PyInstaller (--onedir)
4. Packages into ZIP
5. Uploads artifact: `LawOfficeSystem_Tkinter_Windows7_Portable`

---

## Notes on Windows 7 Compatibility

- Uses **Tkinter** (built-in Python, no Qt)
- **SQLite3** (built-in Python)
- Lightweight dependencies only
- Archive folders use **English names** to avoid Windows 7 path issues
- Built with `--onedir` for best Windows 7 compatibility
