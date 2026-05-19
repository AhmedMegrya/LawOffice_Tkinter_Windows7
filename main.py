import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys

# Ensure base directory is in path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

import database as db
from auth import login

NAVY = "#1a2a4a"
GOLD = "#c8a84b"
LIGHT_GRAY = "#f0f0f0"
WHITE = "#ffffff"
DARK_TEXT = "#222222"

OFFICE_NAME = "مكتب المستشار/ أحمد شعبان مجرية للمحاماة والاستشارات القانونية"


class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("تسجيل الدخول - " + OFFICE_NAME)
        self.geometry("480x380")
        self.resizable(False, False)
        self.configure(bg=NAVY)
        self.center_window(480, 380)
        self.build_ui()

    def center_window(self, w, h):
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def build_ui(self):
        # Title
        tk.Label(self, text=OFFICE_NAME, font=("Arial", 10, "bold"),
                 bg=NAVY, fg=GOLD, wraplength=440, justify='center').pack(pady=20, padx=20)
        tk.Label(self, text="نظام إدارة المكتب", font=("Arial", 16, "bold"),
                 bg=NAVY, fg=WHITE).pack(pady=5)

        # Login card
        card = tk.Frame(self, bg=WHITE, padx=30, pady=25)
        card.pack(padx=40, pady=15, fill='x')

        tk.Label(card, text="اسم المستخدم", font=("Arial", 11), bg=WHITE, anchor='e').pack(fill='x')
        self.username_var = tk.StringVar(value="admin")
        self.username_entry = tk.Entry(card, textvariable=self.username_var, font=("Arial", 12),
                                       justify='right', bd=1, relief='solid')
        self.username_entry.pack(fill='x', pady=(3, 10), ipady=5)

        tk.Label(card, text="كلمة المرور", font=("Arial", 11), bg=WHITE, anchor='e').pack(fill='x')
        self.password_var = tk.StringVar(value="admin123")
        self.password_entry = tk.Entry(card, textvariable=self.password_var, font=("Arial", 12),
                                       show='*', justify='right', bd=1, relief='solid')
        self.password_entry.pack(fill='x', pady=(3, 15), ipady=5)

        tk.Button(card, text="تسجيل الدخول", font=("Arial", 13, "bold"),
                  bg=NAVY, fg=WHITE, command=self.do_login, pady=10, relief='flat', cursor='hand2').pack(fill='x')

        self.bind('<Return>', lambda e: self.do_login())

        tk.Label(self, text="بيانات افتراضية: admin / admin123",
                 font=("Arial", 9), bg=NAVY, fg="#aaaaaa").pack(pady=5)

    def do_login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()
        user = login(username, password)
        if user:
            self.destroy()
            app = MainApp(user)
            app.mainloop()
        else:
            messagebox.showerror("خطأ", "اسم المستخدم أو كلمة المرور غير صحيحة")


class MainApp(tk.Tk):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.title(f"نظام إدارة المكتب - {OFFICE_NAME}")
        self.configure(bg=LIGHT_GRAY)
        self.state('zoomed')  # Maximize on Windows
        self.center_window()
        self.build_ui()

    def center_window(self):
        try:
            self.state('zoomed')
        except Exception:
            self.geometry("1200x700")

    def build_ui(self):
        # Top bar
        topbar = tk.Frame(self, bg=NAVY, height=50)
        topbar.pack(fill='x', side='top')
        topbar.pack_propagate(False)

        tk.Label(topbar, text=OFFICE_NAME, font=("Arial", 11, "bold"),
                 bg=NAVY, fg=GOLD, anchor='e').pack(side='right', padx=20, pady=10)
        tk.Label(topbar, text=f"مرحباً، {self.user['full_name'] or self.user['username']}",
                 font=("Arial", 10), bg=NAVY, fg=WHITE, anchor='w').pack(side='left', padx=20)
        tk.Button(topbar, text="خروج", font=("Arial", 10), bg="#f44336", fg=WHITE,
                  command=self.logout, relief='flat', padx=10, cursor='hand2').pack(side='left', padx=5)

        # Sidebar
        sidebar = tk.Frame(self, bg=NAVY, width=200)
        sidebar.pack(fill='y', side='right')
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="القائمة الرئيسية", font=("Arial", 11, "bold"),
                 bg=NAVY, fg=GOLD, pady=15).pack(fill='x')
        ttk.Separator(sidebar, orient='horizontal').pack(fill='x', padx=10)

        self.menu_buttons = []
        menus = [
            ("🏠 لوحة التحكم", "dashboard"),
            ("👥 العملاء", "clients"),
            ("⚖️ القضايا", "cases"),
            ("📅 الجلسات", "sessions"),
            ("💰 الأتعاب", "fees"),
            ("📉 المصروفات", "expenses"),
            ("📜 التوكيلات", "powers"),
            ("🗂️ الأرشيف", "archive"),
            ("💾 النسخ الاحتياطي", "backup"),
        ]

        for label, key in menus:
            btn = tk.Button(sidebar, text=label, font=("Arial", 10),
                            bg=NAVY, fg=WHITE, anchor='e', relief='flat',
                            padx=15, pady=10, cursor='hand2',
                            command=lambda k=key: self.show_page(k),
                            activebackground=GOLD, activeforeground=NAVY)
            btn.pack(fill='x')
            self.menu_buttons.append((key, btn))

        # Main content area
        self.content_frame = tk.Frame(self, bg=LIGHT_GRAY)
        self.content_frame.pack(fill='both', expand=True, side='left')

        # Load pages
        self.pages = {}
        self.show_page("dashboard")

    def show_page(self, key):
        # Highlight active button
        for k, btn in self.menu_buttons:
            btn.configure(bg=GOLD if k == key else NAVY,
                          fg=NAVY if k == key else WHITE)

        # Lazy load pages
        if key not in self.pages:
            frame = self.create_page(key)
            if frame:
                frame.place(relx=0, rely=0, relwidth=1, relheight=1, in_=self.content_frame)
                self.pages[key] = frame
        else:
            frame = self.pages[key]
            # Refresh if supported
            if hasattr(frame, 'refresh'):
                frame.refresh()
            elif hasattr(frame, 'load_data'):
                frame.load_data()
            elif hasattr(frame, 'load_cases'):
                frame.load_cases()

        # Raise this page
        if key in self.pages:
            self.pages[key].lift()

    def create_page(self, key):
        from ui.dashboard import DashboardFrame
        from ui.clients import ClientsFrame
        from ui.cases import CasesFrame
        from ui.sessions import SessionsFrame
        from ui.fees import FeesFrame
        from ui.expenses import ExpensesFrame
        from ui.powers import PowersFrame
        from ui.archive import ArchiveFrame
        from ui.backup import BackupFrame

        mapping = {
            'dashboard': DashboardFrame,
            'clients': ClientsFrame,
            'cases': CasesFrame,
            'sessions': SessionsFrame,
            'fees': FeesFrame,
            'expenses': ExpensesFrame,
            'powers': PowersFrame,
            'archive': ArchiveFrame,
            'backup': BackupFrame,
        }
        cls = mapping.get(key)
        if cls:
            return cls(self.content_frame)
        return None

    def logout(self):
        if messagebox.askyesno("تسجيل الخروج", "هل تريد تسجيل الخروج؟"):
            self.destroy()
            login_win = LoginWindow()
            login_win.mainloop()


def main():
    # Initialize DB
    db.init_db()
    # Create required directories
    for d in ['Archive', 'Backups', 'assets']:
        os.makedirs(os.path.join(BASE_DIR, d), exist_ok=True)

    app = LoginWindow()
    app.mainloop()


if __name__ == '__main__':
    main()
