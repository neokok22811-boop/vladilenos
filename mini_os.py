import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import time
import random
import json
import os
import hashlib
from datetime import datetime

class MDIWindow:
    """Класс для окна внутри MDI"""
    def __init__(self, parent, title, width=800, height=500, app_ref=None):
        self.parent = parent
        self.title = title
        self.width = width
        self.height = height
        self.app = app_ref
        self.frame = None
        self.taskbar_btn = None
        self.is_minimized = False
        self.is_paused = False
        
    def create(self):
        self.frame = tk.Frame(self.parent, bg='#0e0e30', 
                              highlightbackground='#6c63ff', highlightthickness=1)
        self.frame.place(x=50, y=50, width=self.width, height=self.height)
        
        title_bar = tk.Frame(self.frame, bg='#1a1a40', height=30)
        title_bar.pack(fill=tk.X)
        title_bar.pack_propagate(False)
        
        title_label = tk.Label(title_bar, text=self.title, font=("Segoe UI", 10),
                               bg='#1a1a40', fg='#f0f0ff')
        title_label.pack(side=tk.LEFT, padx=10)
        
        min_btn = tk.Button(title_bar, text="—", font=("Segoe UI", 10),
                           bg='#1a1a40', fg='#fbbf24', relief='flat',
                           cursor='hand2', command=self.minimize)
        min_btn.pack(side=tk.RIGHT, padx=2)
        
        close_btn = tk.Button(title_bar, text="✕", font=("Segoe UI", 10),
                             bg='#1a1a40', fg='#f87171', relief='flat',
                             cursor='hand2', command=self.close)
        close_btn.pack(side=tk.RIGHT, padx=2)
        
        self.workspace = tk.Frame(self.frame, bg='#0e0e30')
        self.workspace.pack(fill=tk.BOTH, expand=True)
        
        def start_move(event):
            if self.is_paused:
                return
            self.drag_x = event.x
            self.drag_y = event.y
        
        def on_move(event):
            if self.is_paused:
                return
            x = self.frame.winfo_x() + (event.x - self.drag_x)
            y = self.frame.winfo_y() + (event.y - self.drag_y)
            self.frame.place(x=x, y=y)
        
        title_bar.bind('<Button-1>', start_move)
        title_bar.bind('<B1-Motion>', on_move)
        
        return self.workspace
    
    def pause(self):
        """Приостановить окно"""
        self.is_paused = True
        if self.frame:
            self.pause_overlay = tk.Frame(self.frame, bg='black', bd=0)
            self.pause_overlay.place(x=0, y=0, relwidth=1, relheight=1)
            self.pause_overlay.lower()
            
            self.pause_label = tk.Label(self.pause_overlay, text="⏸ ПРИОСТАНОВЛЕНО", 
                                        font=("Segoe UI", 20, "bold"),
                                        bg='black', fg='white', anchor='center')
            self.pause_label.place(relx=0.5, rely=0.5, anchor='center')
            
            self.frame.configure(cursor='watch')
            for widget in self.frame.winfo_children():
                if widget != self.pause_overlay:
                    try:
                        widget.configure(state='disabled')
                    except:
                        pass
    
    def resume(self):
        """Возобновить работу окна"""
        self.is_paused = False
        if self.frame:
            if hasattr(self, 'pause_overlay'):
                self.pause_overlay.destroy()
            if hasattr(self, 'pause_label'):
                self.pause_label.destroy()
            
            self.frame.configure(cursor='')
            for widget in self.frame.winfo_children():
                try:
                    widget.configure(state='normal')
                except:
                    pass
    
    def minimize(self):
        if self.is_paused:
            return
        if self.is_minimized:
            self.frame.place(x=50, y=50, width=self.width, height=self.height)
            self.is_minimized = False
        else:
            self.frame.place_forget()
            self.is_minimized = True
    
    def close(self):
        if self.taskbar_btn:
            self.taskbar_btn.destroy()
        self.frame.destroy()
        if hasattr(self.app, 'close_window'):
            self.app.close_window(self.title)

class MiniOS:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Mini-OS v3.0")
        self.root.geometry("1200x700")
        self.root.configure(bg='#0a0a2a')
        
        self.current_user = None
        self.processes = []
        self.next_pid = 1000
        self.cpu_load = 0
        self.logs = []
        self.running = True
        self.open_windows = {}
        self.current_directory = os.path.expanduser("~/Desktop")
        self.task_manager_tree = None
        self.cpu_trend = 0  # Для плавного изменения CPU
        
        self.user_files_dir = os.path.expanduser("~/MiniOS_Files")
        if not os.path.exists(self.user_files_dir):
            os.makedirs(self.user_files_dir)
        
        self.load_users()
        self.show_boot_screen()
    
    def load_users(self):
        self.users = {}
        if os.path.exists('users.json'):
            with open('users.json', 'r') as f:
                self.users = json.load(f)
        if not self.users:
            self.users['admin'] = hashlib.sha256('admin123'.encode()).hexdigest()
            self.save_users()
    
    def save_users(self):
        with open('users.json', 'w') as f:
            json.dump(self.users, f)
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def show_boot_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        boot_frame = tk.Frame(self.root, bg='#0a0a2a')
        boot_frame.pack(fill=tk.BOTH, expand=True)
        
        center = tk.Frame(boot_frame, bg='#0a0a2a')
        center.place(relx=0.5, rely=0.5, anchor='center')
        
        logo = tk.Label(center, text="🖥", font=("Segoe UI", 64), bg='#0a0a2a', fg='#6c63ff')
        logo.pack()
        
        title = tk.Label(center, text="MiniOS v3.0", font=("Segoe UI", 28, "bold"),
                        bg='#0a0a2a', fg='#f0f0ff')
        title.pack(pady=(10, 30))
        
        progress_frame = tk.Frame(center, bg='#2a2a4a', width=300, height=4)
        progress_frame.pack()
        progress_frame.pack_propagate(False)
        
        self.progress = tk.Frame(progress_frame, bg='#6c63ff', width=0, height=4)
        self.progress.pack()
        
        self.status_label = tk.Label(center, text="Инициализация...", font=("Segoe UI", 10),
                                    bg='#0a0a2a', fg='#9898c0')
        self.status_label.pack(pady=(20, 0))
        
        self.boot_progress = 0
        self.animate_boot()
    
    def animate_boot(self):
        messages = ["Загрузка ядра...", "Инициализация памяти...", 
                    "Запуск служб...", "Загрузка интерфейса...", "Готово."]
        
        if self.boot_progress <= 100:
            width = (self.boot_progress / 100) * 300
            self.progress.config(width=width)
            idx = min(int(self.boot_progress / 20), len(messages)-1)
            self.status_label.config(text=messages[idx])
            self.boot_progress += random.randint(3, 8)
            self.root.after(60, self.animate_boot)
        else:
            self.root.after(500, self.show_login)
    
    def show_login(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.root.configure(bg='#0a0a2a')
        
        for _ in range(80):
            x = random.randint(0, 1200)
            y = random.randint(0, 800)
            star = tk.Label(self.root, text="•", font=("Segoe UI", random.randint(6, 10)), 
                           bg='#0a0a2a', fg='white')
            star.place(x=x, y=y)
        
        login_frame = tk.Frame(self.root, bg='#0e0e30', 
                               highlightbackground='#6c63ff', highlightthickness=1)
        login_frame.place(relx=0.5, rely=0.5, anchor='center', width=380, height=440)
        
        icon = tk.Label(login_frame, text="🖥", font=("Segoe UI", 48),
                       bg='#0e0e30', fg='#6c63ff')
        icon.pack(pady=30)
        
        welcome = tk.Label(login_frame, text="Добро пожаловать", 
                          font=("Segoe UI", 20, "bold"),
                          bg='#0e0e30', fg='#f0f0ff')
        welcome.pack()
        
        subtitle = tk.Label(login_frame, text="Mini-OS · Введите данные",
                           font=("Segoe UI", 10), bg='#0e0e30', fg='#9898c0')
        subtitle.pack(pady=(0, 30))
        
        frame = tk.Frame(login_frame, bg='#0e0e30')
        frame.pack(padx=30, fill='x')
        
        user_label = tk.Label(frame, text="ЛОГИН", font=("Segoe UI", 8, "bold"),
                             bg='#0e0e30', fg='#9898c0')
        user_label.pack(anchor='w')
        
        self.username_entry = tk.Entry(frame, font=("Segoe UI", 11),
                                       bg='#1a1a40', fg='#f0f0ff',
                                       relief='flat', highlightthickness=1,
                                       highlightcolor='#6c63ff',
                                       highlightbackground='#2a2a4a')
        self.username_entry.pack(fill='x', pady=(5, 15), ipady=8)
        
        pass_label = tk.Label(frame, text="ПАРОЛЬ", font=("Segoe UI", 8, "bold"),
                             bg='#0e0e30', fg='#9898c0')
        pass_label.pack(anchor='w')
        
        self.password_entry = tk.Entry(frame, font=("Segoe UI", 11),
                                       bg='#1a1a40', fg='#f0f0ff',
                                       show='•', relief='flat',
                                       highlightthickness=1,
                                       highlightcolor='#6c63ff',
                                       highlightbackground='#2a2a4a')
        self.password_entry.pack(fill='x', pady=(5, 25), ipady=8)
        
        login_btn = tk.Button(frame, text="Войти", command=self.do_login,
                             bg='#6c63ff', fg='white', relief='flat',
                             font=("Segoe UI", 11, "bold"), pady=8,
                             cursor='hand2')
        login_btn.pack(fill='x')
        
        btn_frame = tk.Frame(frame, bg='#0e0e30')
        btn_frame.pack(fill='x', pady=10)
        
        reg_btn = tk.Button(btn_frame, text="Регистрация", command=self.show_register,
                           bg='#1a1a40', fg='#9898c0', relief='flat',
                           cursor='hand2')
        reg_btn.pack(side='left', expand=True)
        
        guest_btn = tk.Button(btn_frame, text="Гость", 
                             command=lambda: self.login_success("Гость"),
                             bg='#1a1a40', fg='#9898c0', relief='flat',
                             cursor='hand2')
        guest_btn.pack(side='right', expand=True)
        
        self.username_entry.bind('<Return>', lambda e: self.password_entry.focus())
        self.password_entry.bind('<Return>', lambda e: self.do_login())
    
    def show_register(self):
        win = tk.Toplevel(self.root)
        win.title("Регистрация")
        win.geometry("380x400")
        win.configure(bg='#0e0e30')
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        
        title = tk.Label(win, text="Регистрация", font=("Segoe UI", 16, "bold"),
                        bg='#0e0e30', fg='#f0f0ff')
        title.pack(pady=20)
        
        frame = tk.Frame(win, bg='#0e0e30')
        frame.pack(padx=30, fill='x')
        
        user_label = tk.Label(frame, text="ЛОГИН", bg='#0e0e30', fg='#9898c0')
        user_label.pack(anchor='w')
        reg_user = tk.Entry(frame, bg='#1a1a40', fg='#f0f0ff', relief='flat')
        reg_user.pack(fill='x', pady=(5, 15), ipady=8)
        
        pass_label = tk.Label(frame, text="ПАРОЛЬ", bg='#0e0e30', fg='#9898c0')
        pass_label.pack(anchor='w')
        reg_pass = tk.Entry(frame, bg='#1a1a40', fg='#f0f0ff', show='•', relief='flat')
        reg_pass.pack(fill='x', pady=(5, 15), ipady=8)
        
        confirm_label = tk.Label(frame, text="ПОДТВЕРДИТЕ", bg='#0e0e30', fg='#9898c0')
        confirm_label.pack(anchor='w')
        reg_confirm = tk.Entry(frame, bg='#1a1a40', fg='#f0f0ff', show='•', relief='flat')
        reg_confirm.pack(fill='x', pady=(5, 20), ipady=8)
        
        def do_reg():
            u = reg_user.get().strip()
            p = reg_pass.get()
            c = reg_confirm.get()
            
            if not u or not p:
                messagebox.showerror("Ошибка", "Заполните все поля!")
                return
            if p != c:
                messagebox.showerror("Ошибка", "Пароли не совпадают!")
                return
            if len(p) < 4:
                messagebox.showerror("Ошибка", "Пароль минимум 4 символа!")
                return
            if u in self.users:
                messagebox.showerror("Ошибка", "Пользователь существует!")
                return
            
            self.users[u] = self.hash_password(p)
            self.save_users()
            messagebox.showinfo("Успех", "Регистрация успешна!")
            win.destroy()
        
        reg_btn = tk.Button(frame, text="Зарегистрироваться", command=do_reg,
                           bg='#6c63ff', fg='white', relief='flat', pady=8,
                           cursor='hand2')
        reg_btn.pack(fill='x')
    
    def do_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Ошибка", "Введите логин и пароль!")
            return
        
        if username in self.users and self.users[username] == self.hash_password(password):
            self.login_success(username)
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль!")
    
    def login_success(self, username):
        self.current_user = username
        self.add_log(f"Пользователь {username} вошел в систему", "ВХОД")
        self.create_desktop()
    
    def add_log(self, message, category="ДЕЙСТВИЕ"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        date = datetime.now().strftime("%d.%m.%Y")
        log_entry = f"[{date} {timestamp}] [{category}] [{self.current_user}] {message}"
        self.logs.append(log_entry)
        if len(self.logs) > 300:
            self.logs.pop(0)
    
    def add_to_taskbar(self, title, window_ref):
        btn = tk.Button(self.taskbar_apps, text=title, font=("Segoe UI", 9),
                       bg='#1a1a40', fg='#f0f0ff', relief='flat',
                       cursor='hand2', padx=10, pady=3)
        btn.pack(side=tk.LEFT, padx=2)
        
        def on_click():
            if window_ref.frame and window_ref.frame.winfo_exists():
                if window_ref.is_minimized:
                    window_ref.frame.place(x=50, y=50, width=window_ref.width, height=window_ref.height)
                    window_ref.is_minimized = False
                else:
                    window_ref.frame.lift()
        
        btn.config(command=on_click)
        window_ref.taskbar_btn = btn
        return btn
    
    def create_desktop(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.root.configure(bg='#0a0a2a')
        
        self.desktop_area = tk.Frame(self.root, bg='#0a0a2a')
        self.desktop_area.pack(fill=tk.BOTH, expand=True)
        
        for _ in range(100):
            x = random.randint(0, 1200)
            y = random.randint(0, 700)
            star = tk.Label(self.desktop_area, text="•", font=("Segoe UI", random.randint(6, 10)), 
                           bg='#0a0a2a', fg='white')
            star.place(x=x, y=y)
        
        icons_frame = tk.Frame(self.desktop_area, bg='#0a0a2a')
        icons_frame.pack(pady=50, padx=50, anchor='nw')
        
        icons_data = [
            ("📊", "Диспетчер задач", self.open_task_manager),
            ("🧮", "Калькулятор", self.open_calculator),
            ("📂", "Проводник", self.open_explorer),
            ("📝", "Блокнот", self.open_notepad),
            ("📋", "Системные логи", self.open_logs),
        ]
        
        for i, (icon, text, command) in enumerate(icons_data):
            row = i // 3
            col = i % 3
            
            icon_container = tk.Frame(icons_frame, bg='#0a0a2a')
            icon_container.grid(row=row, column=col, padx=40, pady=30, sticky='n')
            
            icon_btn = tk.Button(icon_container, text=icon, font=("Segoe UI", 36),
                                bg='#0a0a2a', fg='#f0f0ff',
                                relief='flat', cursor='hand2', bd=0,
                                activebackground='#0a0a2a',
                                activeforeground='#6c63ff',
                                command=command)
            icon_btn.pack(pady=(0, 8))
            
            label = tk.Label(icon_container, text=text, font=("Segoe UI", 9),
                            bg='#0a0a2a', fg='#f0f0ff')
            label.pack()
        
        self.create_taskbar()
        self.start_cpu_emulation()
        self.init_processes()
        self.update_time()
    
    def create_taskbar(self):
        taskbar = tk.Frame(self.root, bg='#0a0a2a', height=50)
        taskbar.pack(side=tk.BOTTOM, fill=tk.X)
        taskbar.pack_propagate(False)
        
        start_btn = tk.Button(taskbar, text="⊞", font=("Segoe UI", 14, "bold"),
                             bg='#6c63ff', fg='white', relief='flat',
                             width=3, cursor='hand2', command=self.show_start_menu)
        start_btn.pack(side=tk.LEFT, padx=10, pady=8)
        
        sep = tk.Frame(taskbar, bg='#2a2a4a', width=1, height=30)
        sep.pack(side=tk.LEFT, padx=5)
        
        self.taskbar_apps = tk.Frame(taskbar, bg='#0a0a2a')
        self.taskbar_apps.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        tray = tk.Frame(taskbar, bg='#0a0a2a')
        tray.pack(side=tk.RIGHT, padx=10)
        
        cpu_frame = tk.Frame(tray, bg='#1a1a40', relief='flat')
        cpu_frame.pack(side=tk.LEFT, padx=5, pady=8)
        
        self.cpu_label = tk.Label(cpu_frame, text="CPU: 0%",
                                  font=("Segoe UI", 9, "bold"),
                                  bg='#1a1a40', fg='#34d399')
        self.cpu_label.pack(padx=8, pady=4)
        
        user_frame = tk.Frame(tray, bg='#1a1a40', relief='flat')
        user_frame.pack(side=tk.LEFT, padx=5, pady=8)
        
        user_label = tk.Label(user_frame, text=f"👤 {self.current_user}",
                             font=("Segoe UI", 9), bg='#1a1a40', fg='#9898c0')
        user_label.pack(padx=8, pady=4)
        
        time_frame = tk.Frame(tray, bg='#1a1a40', relief='flat')
        time_frame.pack(side=tk.LEFT, padx=5, pady=8)
        
        self.time_label = tk.Label(time_frame, text="00:00\n00.00.0000",
                                  font=("Segoe UI", 9), bg='#1a1a40', fg='#f0f0ff')
        self.time_label.pack(padx=8, pady=4)
        
        logout_btn = tk.Button(tray, text="🔒", font=("Segoe UI", 10),
                              bg='#1a1a40', fg='#f87171', relief='flat',
                              cursor='hand2', command=self.logout)
        logout_btn.pack(side=tk.LEFT, padx=5, pady=8)
    
    def show_start_menu(self):
        menu = tk.Toplevel(self.root)
        menu.overrideredirect(True)
        menu.configure(bg='#0e0e30')
        
        x = self.root.winfo_x() + 10
        y = self.root.winfo_y() + self.root.winfo_height() - 400
        menu.geometry(f"280x350+{x}+{y}")
        
        header = tk.Frame(menu, bg='#0e0e30', height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        user_icon = tk.Label(header, text="👤", font=("Segoe UI", 28),
                            bg='#0e0e30', fg='#6c63ff')
        user_icon.pack(pady=(10, 0))
        
        user_name = tk.Label(header, text=self.current_user, font=("Segoe UI", 11, "bold"),
                            bg='#0e0e30', fg='#f0f0ff')
        user_name.pack()
        
        sep = tk.Frame(menu, bg='#2a2a4a', height=1)
        sep.pack(fill=tk.X, pady=5)
        
        items = [
            ("📊 Диспетчер задач", self.open_task_manager),
            ("🧮 Калькулятор", self.open_calculator),
            ("📂 Проводник", self.open_explorer),
            ("📝 Блокнот", self.open_notepad),
            ("📋 Системные логи", self.open_logs),
            ("---", None),
            ("🔒 Выйти", self.logout)
        ]
        
        for text, command in items:
            if text == "---":
                sep2 = tk.Frame(menu, bg='#2a2a4a', height=1)
                sep2.pack(fill=tk.X, pady=5)
            else:
                btn = tk.Button(menu, text=text, font=("Segoe UI", 10),
                               bg='#0e0e30', fg='#9898c0', relief='flat',
                               anchor='w', padx=20, pady=8,
                               cursor='hand2',
                               command=lambda c=command: [c(), menu.destroy()])
                btn.pack(fill=tk.X)
                btn.bind('<Enter>', lambda e, b=btn: b.configure(bg='#1a1a40', fg='#f0f0ff'))
                btn.bind('<Leave>', lambda e, b=btn: b.configure(bg='#0e0e30', fg='#9898c0'))
        
        menu.focus_set()
    
    def start_cpu_emulation(self):
        """Реалистичная эмуляция загрузки CPU (без psutil)"""
        def emulate():
            last_load = 0
            while self.running:
                # Плавное изменение нагрузки (имитация реального поведения)
                change = random.randint(-15, 15)
                new_load = last_load + change
                
                # Ограничиваем от 0 до 100
                if new_load > 100:
                    new_load = 100
                elif new_load < 0:
                    new_load = 0
                
                # Иногда создаем всплески нагрузки (как при открытии программ)
                if random.random() < 0.1:  # 10% вероятность всплеска
                    new_load = min(100, new_load + random.randint(20, 50))
                
                self.cpu_load = new_load
                last_load = self.cpu_load
                
                # Обновляем CPU для процессов
                for proc in self.processes:
                    if proc.get('status') == 'running':
                        if proc.get('real_process', False):
                            # Системные процессы: нагрузка зависит от общей
                            proc['cpu'] = random.randint(int(self.cpu_load * 0.3), int(self.cpu_load * 0.8))
                        else:
                            # Наши приложения: небольшая нагрузка
                            proc['cpu'] = random.randint(1, 25)
                
                self.root.after(0, self.update_cpu_display)
                time.sleep(1)
        
        thread = threading.Thread(target=emulate, daemon=True)
        thread.start()
    
    def update_cpu_display(self):
        if hasattr(self, 'cpu_label') and self.cpu_label.winfo_exists():
            self.cpu_label.config(text=f"CPU: {self.cpu_load}%")
            if self.cpu_load > 70:
                self.cpu_label.config(fg='#f87171')
            elif self.cpu_load > 40:
                self.cpu_label.config(fg='#fbbf24')
            else:
                self.cpu_label.config(fg='#34d399')
    
    def update_time(self):
        if hasattr(self, 'time_label') and self.time_label.winfo_exists():
            now = datetime.now()
            time_str = now.strftime("%H:%M")
            date_str = now.strftime("%d.%m.%Y")
            self.time_label.config(text=f"{time_str}\n{date_str}")
            self.root.after(1000, self.update_time)
    
    def init_processes(self):
    
        self.processes = [
        {"name": "System", "pid": 4, "status": "running", "cpu": 0, "window": None, "real_process": True},
    ]
    
    def update_process_list(self):
        """Обновление списка процессов на основе открытых окон"""
        # Сохраняем системные процессы
        self.processes = [p for p in self.processes if p.get('real_process', False)]
        
        # Добавляем открытые приложения
        for title, window in self.open_windows.items():
            exists = False
            for p in self.processes:
                if p['name'] == title:
                    exists = True
                    break
            if not exists:
                self.processes.append({
                    'name': title,
                    'pid': self.next_pid,
                    'status': 'running',
                    'cpu': 0,
                    'window': window,
                    'real_process': False
                })
                self.next_pid += 1
        
        # Обновляем диспетчер задач
        self.refresh_task_manager()
    
    def refresh_task_manager(self):
        """Обновить таблицу в диспетчере задач"""
        if "Диспетчер задач" in self.open_windows and self.task_manager_tree:
            try:
                for item in self.task_manager_tree.get_children():
                    self.task_manager_tree.delete(item)
                for proc in self.processes:
                    status_text = "● running" if proc['status'] == 'running' else "⏸ paused"
                    self.task_manager_tree.insert('', 'end', values=(proc['pid'], proc['name'], status_text, f"{proc['cpu']}%"))
            except:
                pass
    
    def close_window(self, title):
        if title in self.open_windows:
            del self.open_windows[title]
        self.update_process_list()
    
    def open_task_manager(self):
        if "Диспетчер задач" in self.open_windows:
            self.open_windows["Диспетчер задач"].frame.lift()
            return
        
        self.add_log("Открыт Диспетчер задач", "ПРИЛОЖЕНИЕ")
        
        window = MDIWindow(self.desktop_area, "Диспетчер задач", 800, 500, self)
        workspace = window.create()
        self.open_windows["Диспетчер задач"] = window
        self.add_to_taskbar("📊 Диспетчер задач", window)
        self.update_process_list()
        
        columns = ('PID', 'Имя', 'Статус', 'CPU %')
        tree = ttk.Treeview(workspace, columns=columns, show='headings', height=15)
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.task_manager_tree = tree
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        selected_pid = None
        
        def on_select(event):
            nonlocal selected_pid
            selection = tree.selection()
            if selection:
                item = tree.item(selection[0])
                selected_pid = int(item['values'][0])
        
        tree.bind('<<TreeviewSelect>>', on_select)
        
        def refresh():
            self.update_process_list()
        
        def pause_process():
            nonlocal selected_pid
            if selected_pid:
                for proc in self.processes:
                    if proc['pid'] == selected_pid and not proc.get('real_process', False):
                        if proc['status'] == 'running':
                            proc['status'] = 'paused'
                            if proc.get('window'):
                                proc['window'].pause()
                            self.add_log(f"Приостановлен процесс: {proc['name']}", "ПРОЦЕСС")
                            refresh()
                        break
        
        def resume_process():
            nonlocal selected_pid
            if selected_pid:
                for proc in self.processes:
                    if proc['pid'] == selected_pid and not proc.get('real_process', False):
                        if proc['status'] == 'paused':
                            proc['status'] = 'running'
                            if proc.get('window'):
                                proc['window'].resume()
                            self.add_log(f"Возобновлен процесс: {proc['name']}", "ПРОЦЕСС")
                            refresh()
                        break
        
        def terminate_process():
            nonlocal selected_pid
            if selected_pid:
                for proc in self.processes:
                    if proc['pid'] == selected_pid and not proc.get('real_process', False):
                        if proc.get('window'):
                            proc['window'].close()
                        self.add_log(f"Завершен процесс: {proc['name']}", "ПРОЦЕСС")
                        refresh()
                        selected_pid = None
                        break
        
        btn_frame = tk.Frame(workspace, bg='#0e0e30')
        btn_frame.pack(pady=10)
        
        buttons = [
            ("⏸ Приостановить", pause_process, '#fbbf24', 'black'),
            ("▶ Возобновить", resume_process, '#34d399', 'white'),
            ("✖ Завершить", terminate_process, '#f87171', 'white')
        ]
        
        for text, cmd, bg, fg in buttons:
            btn = tk.Button(btn_frame, text=text, command=cmd,
                           bg=bg, fg=fg, relief='flat', padx=12, pady=5,
                           cursor='hand2')
            btn.pack(side=tk.LEFT, padx=5)
        
        refresh()
        
        def auto_refresh():
            if window.frame and window.frame.winfo_exists():
                for item in tree.get_children():
                    values = tree.item(item)['values']
                    if len(values) >= 1:
                        pid = int(values[0])
                        for proc in self.processes:
                            if proc['pid'] == pid:
                                tree.item(item, values=(proc['pid'], proc['name'], 
                                                       '● running' if proc['status'] == 'running' else '⏸ paused',
                                                       f"{proc['cpu']}%"))
                window.frame.after(2000, auto_refresh)
        
        auto_refresh()
    
    def open_calculator(self):
        if "Калькулятор" in self.open_windows:
            self.open_windows["Калькулятор"].frame.lift()
            return
        
        self.add_log("Открыт Калькулятор", "ПРИЛОЖЕНИЕ")
        
        window = MDIWindow(self.desktop_area, "Калькулятор", 320, 450, self)
        workspace = window.create()
        self.open_windows["Калькулятор"] = window
        self.add_to_taskbar("🧮 Калькулятор", window)
        self.update_process_list()
        
        expression = ""
        result_var = tk.StringVar(value="0")
        
        display = tk.Entry(workspace, textvariable=result_var, font=("Segoe UI", 28, "bold"),
                          bg='#1a1a40', fg='#f0f0ff', relief='flat', justify='right',
                          state='readonly', readonlybackground='#1a1a40')
        display.pack(fill='x', padx=20, pady=20, ipady=10)
        
        buttons = [
            ['C', '←', '%', '/'],
            ['7', '8', '9', '*'],
            ['4', '5', '6', '-'],
            ['1', '2', '3', '+'],
            ['0', '.', '=', '']
        ]
        
        def click(value):
            nonlocal expression
            if value == '=':
                try:
                    result = eval(expression)
                    result_var.set(str(result))
                    expression = str(result)
                except:
                    result_var.set("Ошибка")
                    expression = ""
            elif value == 'C':
                expression = ""
                result_var.set("0")
            elif value == '←':
                expression = expression[:-1]
                result_var.set(expression if expression else "0")
            else:
                expression += str(value)
                result_var.set(expression)
        
        frame = tk.Frame(workspace, bg='#0e0e30')
        frame.pack(expand=True, fill='both', padx=20, pady=10)
        
        for row in buttons:
            btn_row = tk.Frame(frame, bg='#0e0e30')
            btn_row.pack(expand=True, fill='both', pady=5)
            for btn_text in row:
                if btn_text:
                    if btn_text in ['=', '+', '-', '*', '/', '%']:
                        color = '#6c63ff'
                    elif btn_text in ['C', '←']:
                        color = '#f87171'
                    else:
                        color = '#1a1a40'
                    
                    btn = tk.Button(btn_row, text=btn_text, font=("Segoe UI", 14, "bold"),
                                   bg=color, fg='white', relief='flat',
                                   cursor='hand2',
                                   command=lambda x=btn_text: click(x))
                    btn.pack(side=tk.LEFT, expand=True, fill='both', padx=3)
    
    def open_explorer(self):
        if "Проводник" in self.open_windows:
            self.open_windows["Проводник"].frame.lift()
            return
        
        self.add_log("Открыт Проводник", "ПРИЛОЖЕНИЕ")
        
        window = MDIWindow(self.desktop_area, "Проводник", 900, 550, self)
        workspace = window.create()
        self.open_windows["Проводник"] = window
        self.add_to_taskbar("📂 Проводник", window)
        self.update_process_list()
        
        nav_frame = tk.Frame(workspace, bg='#1a1a40', height=40)
        nav_frame.pack(fill=tk.X)
        nav_frame.pack_propagate(False)
        
        def go_up():
            parent = os.path.dirname(self.current_directory)
            if parent != self.current_directory:
                self.current_directory = parent
                refresh_file_list()
        
        def refresh_file_list():
            file_list.delete(0, tk.END)
            try:
                items = os.listdir(self.current_directory)
                for item in sorted(items):
                    full_path = os.path.join(self.current_directory, item)
                    if os.path.isdir(full_path):
                        file_list.insert(tk.END, f"📁 {item}")
                    else:
                        ext = os.path.splitext(item)[1].lower()
                        if ext == '.txt':
                            file_list.insert(tk.END, f"📝 {item}")
                        else:
                            file_list.insert(tk.END, f"📄 {item}")
                path_label.config(text=self.current_directory)
            except Exception as e:
                file_list.insert(tk.END, f"Ошибка: {e}")
        
        def open_item(event):
            selection = file_list.curselection()
            if selection:
                item = file_list.get(selection[0])
                name = item[2:]
                full_path = os.path.join(self.current_directory, name)
                if os.path.isdir(full_path):
                    self.current_directory = full_path
                    refresh_file_list()
                elif name.endswith('.txt'):
                    self.open_notepad_file(full_path)
        
        def create_folder():
            from tkinter import simpledialog
            name = simpledialog.askstring("Создать папку", "Введите имя папки:")
            if name:
                new_path = os.path.join(self.current_directory, name)
                try:
                    os.makedirs(new_path)
                    self.add_log(f"Создана папка: {name}", "ПРОВОДНИК")
                    refresh_file_list()
                except Exception as e:
                    messagebox.showerror("Ошибка", str(e))
        
        up_btn = tk.Button(nav_frame, text="⬆ Наверх", command=go_up,
                          bg='#1a1a40', fg='#f0f0ff', relief='flat',
                          cursor='hand2', padx=10)
        up_btn.pack(side=tk.LEFT, padx=5, pady=5)
        
        new_folder_btn = tk.Button(nav_frame, text="📁 Новая папка", command=create_folder,
                                  bg='#1a1a40', fg='#f0f0ff', relief='flat',
                                  cursor='hand2', padx=10)
        new_folder_btn.pack(side=tk.LEFT, padx=5, pady=5)
        
        path_label = tk.Label(nav_frame, text="", font=("Segoe UI", 9),
                             bg='#1a1a40', fg='#6c63ff')
        path_label.pack(side=tk.RIGHT, padx=10)
        
        file_frame = tk.Frame(workspace, bg='#0e0e30')
        file_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(file_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        file_list = tk.Listbox(file_frame, bg='#1a1a40', fg='#f0f0ff',
                              font=("Segoe UI", 10), yscrollcommand=scrollbar.set,
                              selectbackground='#6c63ff')
        file_list.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=file_list.yview)
        
        file_list.bind('<Double-1>', open_item)
        refresh_file_list()
    
    def open_notepad_file(self, filepath=None):
        window_title = "Блокнот"
        if window_title in self.open_windows:
            self.open_windows[window_title].frame.lift()
            return
        
        self.add_log("Открыт Блокнот", "ПРИЛОЖЕНИЕ")
        
        window = MDIWindow(self.desktop_area, window_title, 700, 550, self)
        workspace = window.create()
        self.open_windows[window_title] = window
        self.add_to_taskbar("📝 Блокнот", window)
        self.update_process_list()
        
        current_file = filepath
        
        text_area = scrolledtext.ScrolledText(workspace, font=("Consolas", 11),
                                              bg='#1a1a40', fg='#f0f0ff',
                                              insertbackground='#f0f0ff',
                                              relief='flat', wrap=tk.WORD)
        text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        status_frame = tk.Frame(workspace, bg='#0e0e30', height=25)
        status_frame.pack(fill=tk.X)
        status_frame.pack_propagate(False)
        
        status_label = tk.Label(status_frame, text="Готово", font=("Segoe UI", 9),
                               bg='#0e0e30', fg='#9898c0')
        status_label.pack(side=tk.LEFT, padx=10)
        
        toolbar = tk.Frame(workspace, bg='#0e0e30', height=35)
        toolbar.pack(fill=tk.X)
        toolbar.pack_propagate(False)
        
        def new_file():
            nonlocal current_file
            text_area.delete(1.0, tk.END)
            current_file = None
            self.add_log("Создан новый файл в Блокноте", "БЛОКНОТ")
            status_label.config(text="Создан новый файл")
        
        def save_file():
            nonlocal current_file
            if not current_file:
                filepath = filedialog.asksaveasfilename(defaultextension=".txt",
                                                       initialdir=self.user_files_dir,
                                                       filetypes=[("Text files", "*.txt")])
                if filepath:
                    current_file = filepath
                else:
                    return
            with open(current_file, 'w', encoding='utf-8') as f:
                f.write(text_area.get(1.0, tk.END))
            self.add_log(f"Сохранен файл: {current_file}", "БЛОКНОТ")
            status_label.config(text=f"Сохранено: {os.path.basename(current_file)}")
        
        def open_file():
            nonlocal current_file
            filepath = filedialog.askopenfilename(initialdir=self.user_files_dir,
                                                 filetypes=[("Text files", "*.txt")])
            if filepath:
                with open(filepath, 'r', encoding='utf-8') as f:
                    text_area.delete(1.0, tk.END)
                    text_area.insert(1.0, f.read())
                current_file = filepath
                self.add_log(f"Открыт файл: {filepath}", "БЛОКНОТ")
                status_label.config(text=f"Открыто: {os.path.basename(filepath)}")
        
        if filepath:
            with open(filepath, 'r', encoding='utf-8') as f:
                text_area.insert(1.0, f.read())
            current_file = filepath
            status_label.config(text=f"Открыто: {os.path.basename(filepath)}")
        
        new_btn = tk.Button(toolbar, text="📄 Новый", command=new_file,
                           bg='#1a1a40', fg='white', relief='flat', padx=10, pady=3,
                           cursor='hand2')
        new_btn.pack(side=tk.LEFT, padx=5)
        
        open_btn = tk.Button(toolbar, text="📂 Открыть", command=open_file,
                            bg='#1a1a40', fg='white', relief='flat', padx=10, pady=3,
                            cursor='hand2')
        open_btn.pack(side=tk.LEFT, padx=5)
        
        save_btn = tk.Button(toolbar, text="💾 Сохранить", command=save_file,
                            bg='#1a1a40', fg='white', relief='flat', padx=10, pady=3,
                            cursor='hand2')
        save_btn.pack(side=tk.LEFT, padx=5)
        
        def update_status(event=None):
            content = text_area.get(1.0, tk.END)
            chars = len(content) - 1
            lines = len(content.split('\n'))
            status_label.config(text=f"Символов: {chars} | Строк: {lines}")
        
        text_area.bind('<KeyRelease>', update_status)
        update_status()
    
    def open_notepad(self):
        self.open_notepad_file()
    
    def open_logs(self):
        if "Системные логи" in self.open_windows:
            self.open_windows["Системные логи"].frame.lift()
            return
        
        self.add_log("Открыт просмотр системных логов", "ПРИЛОЖЕНИЕ")
        
        window = MDIWindow(self.desktop_area, "Системные логи", 850, 550, self)
        workspace = window.create()
        self.open_windows["Системные логи"] = window
        self.add_to_taskbar("📋 Логи", window)
        self.update_process_list()
        
        log_text = scrolledtext.ScrolledText(workspace, font=("Consolas", 10),
                                             bg='#1a1a40', fg='#f0f0ff', relief='flat')
        log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        def update_logs():
            if window.frame and window.frame.winfo_exists():
                log_text.delete(1.0, tk.END)
                for entry in reversed(self.logs[-200:]):
                    log_text.insert(tk.END, entry + "\n")
                log_text.see(tk.END)
                window.frame.after(1000, update_logs)
        
        def clear_logs():
            self.logs = []
            self.add_log("Логи очищены", "СИСТЕМА")
        
        btn_frame = tk.Frame(workspace, bg='#0e0e30')
        btn_frame.pack(pady=10)
        
        clear_btn = tk.Button(btn_frame, text="🗑 Очистить", command=clear_logs,
                             bg='#f59e0b', fg='white', relief='flat', padx=15, pady=5,
                             cursor='hand2')
        clear_btn.pack()
        
        update_logs()
    
    def logout(self):
        if messagebox.askyesno("Выход", "Вы уверены, что хотите выйти?"):
            self.add_log(f"Пользователь {self.current_user} вышел из системы", "ВЫХОД")
            self.current_user = None
            self.show_login()
    
    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", lambda: self.root.quit())
        self.root.mainloop()

if __name__ == "__main__":
    app = MiniOS()
    app.run()
