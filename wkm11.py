# -*- coding: utf-8 -*-
"""
Windows Key Manager — by zxcxamazik
Управление ключами активации Windows 11 (KMS)
Запускать от имени администратора.

Зависимости:
    pip install customtkinter
"""

import os
import sys
import ctypes
import queue
import threading
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox

import customtkinter as ctk

# ─────────────────────────── helpers ───────────────────────────

def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def get_slmgr_path():
    windir = os.environ.get('WINDIR', r'C:\Windows')
    sysnative = os.path.join(windir, 'Sysnative', 'slmgr.vbs')
    if os.path.exists(sysnative):
        return sysnative
    return os.path.join(windir, 'System32', 'slmgr.vbs')


GVLK_KEYS = [
    ("Home (Домашняя)",             "TX9XD-98N7V-6WMQ6-BX7FG-H8Q99"),
    ("Home N",                      "3KHY7-WNT83-DGQKR-F7HPR-844BM"),
    ("Home Single Language",        "7HNRX-D7KGG-3K4RQ-4WPJ4-YTDFH"),
    ("Home Country Specific",       "PVMJN-6DFY6-9CCP6-7BKTT-D3WVR"),
    ("Pro (Профессиональная)",      "W269N-WFGWX-YVC9B-4J6C9-T83GX"),
    ("Pro N",                       "MH37W-N47XK-V7XM9-C7227-GCQG9"),
    ("Pro for Workstations",        "NRG8B-VKK3Q-CXVCJ-9G2XF-6Q84J"),
    ("Pro for Workstations N",      "9FNHH-K3HBT-3W4TD-6383H-6XYWF"),
    ("Pro Education",               "6TP4R-GNPTD-KYYHQ-7B7DP-J447Y"),
    ("Pro Education N",             "YVWGF-BXNMC-HTQYQ-CPQ99-66QFC"),
    ("Education (Образовательная)", "NW6C2-QMPVW-D7KKK-3GKT6-VCFB2"),
    ("Education N",                 "2WH4N-8QGBV-H22JP-CT43Q-MDWWJ"),
    ("Enterprise (Корпоративная)",  "NPPR9-FWDCX-D2C8J-H872K-2YT43"),
    ("Enterprise N",                "DPH2V-TTNVB-4X9Q3-TJR4H-KHJW4"),
    ("Enterprise G",                "YYVX9-NTFWV-6MDM3-9PT4T-4M68B"),
    ("Enterprise G N",              "44RPN-FTY23-9VTTB-MP9BX-T84FV"),
]

# ─────────────────────────── XP palette ───────────────────────────

XP_BG            = '#ECE9D8'  # Классический серый фон XP
XP_BORDER_BLUE   = '#0831D9'  # Синяя внешняя рамка окна
XP_GROUP_BG      = '#FFFFFF'  # Фон внутри групбоксов
XP_TITLE_LEFT    = '#0058EE'  # Градиент шапки (лево)
XP_TITLE_RIGHT   = '#3D8CF0'  # Градиент шапки (право)
XP_CLOSE_BG      = '#E96D64'
XP_CLOSE_HOVER   = '#F07D74'
XP_BTN_BLUE      = '#3D8CF0'
XP_BTN_HOVER     = '#6DA5F3'
FONT_MAIN        = ('Tahoma', 10)
FONT_BOLD        = ('Tahoma', 10, 'bold')
FONT_TITLE       = ('Trebuchet MS', 11, 'bold')


# ─────────────────────────── XP widgets ───────────────────────────

class XPButton(tk.Button):
    """Классическая кнопка Windows XP (объемная, без скруглений)."""
    def __init__(self, master, **kw):
        defaults = dict(
            font=FONT_MAIN,
            bg=XP_BG, fg='black',
            activebackground='#D6D2C2', activeforeground='black',
            relief='raised', bd=1, highlightthickness=0,
            padx=12, pady=4, cursor='hand2'
        )
        defaults.update(kw)
        super().__init__(master, **defaults)


class XPGroupBox(tk.Frame):
    """Групп-бокс в стиле Windows XP."""
    def __init__(self, master, title, **kw):
        super().__init__(master, bg=XP_BG, **kw)

        self.content = tk.Frame(
            self, bg=XP_BG,
            highlightbackground='#D0D0BF',
            highlightcolor='#D0D0BF',
            highlightthickness=1, bd=0
        )
        self.content.pack(fill='both', expand=True, pady=(8, 0))

        self.title_label = tk.Label(
            self, text=title, font=FONT_MAIN,
            fg='#003C74', bg=XP_BG, bd=0
        )
        self.title_label.place(x=10, y=0, anchor='nw')


class XPTitleBar(tk.Canvas):
    """Точная копия шапки Windows XP Luna."""
    HEIGHT = 30

    def __init__(self, master, window, title):
        super().__init__(
            master, height=self.HEIGHT, highlightthickness=0, bd=0, bg=XP_BORDER_BLUE
        )
        self.window = window
        self.title_text = title
        self._hover = None
        self._dragging = False
        self._drag_ox = 0
        self._drag_oy = 0
        self.btn_rects = {}

        self.bind('<Configure>',   lambda e: self._redraw())
        self.bind('<Button-1>',    self._on_press)
        self.bind('<B1-Motion>',   self._on_drag)
        self.bind('<ButtonRelease-1>', self._on_release)
        self.bind('<Motion>',      self._on_motion)
        self.bind('<Leave>',       lambda e: self._set_hover(None))

    def _redraw(self):
        self.delete('all')
        w = self.winfo_width() or self.window.winfo_width() or 820
        h = self.HEIGHT
        radius = 6  # Пиксельное скругление углов

        # 1. Фон (Градиент)
        for x in range(w):
            t = x / max(w - 1, 1)
            r = int(0x00 + (0x3D - 0x00) * t)
            g = int(0x58 + (0x8C - 0x58) * t)
            b = int(0xEE + (0xF0 - 0xEE) * t)
            self.create_line(x, 0, x, h, fill=f'#{r:02x}{g:02x}{b:02x}')

        # 2. Верхний белый блик
        self.create_line(radius, 1, w - radius, 1, fill='#A8CBF8')

        # 3. Пиксельные скругления (закрашиваем углы синим цветом рамки)
        # Левый верхний
        self.create_rectangle(0, 0, radius, radius, fill=XP_BORDER_BLUE, outline='')
        self.create_arc(0, 0, radius*2, radius*2, start=90, extent=90, fill=XP_TITLE_LEFT, outline='')
        # Правый верхний
        self.create_rectangle(w-radius, 0, w, radius, fill=XP_BORDER_BLUE, outline='')
        self.create_arc(w-radius*2, 0, w, radius*2, start=0, extent=90, fill=XP_TITLE_RIGHT, outline='')

        # 4. Текст заголовка с тенью
        self.create_text(10, h // 2 + 1, text=self.title_text, anchor='w', fill='#002255', font=FONT_TITLE)
        self.create_text(10, h // 2, text=self.title_text, anchor='w', fill='white', font=FONT_TITLE)

        # 5. Кнопки управления
        bw, bh = 21, 21
        by = (h - bh) // 2
        cx = w - bw - 4
        mx = cx - bw - 2
        nm = mx - bw - 2

        self.btn_rects['close'] = (cx, by, cx+bw, by+bh)
        self.btn_rects['max']   = (mx, by, mx+bw, by+bh)
        self.btn_rects['min']   = (nm, by, nm+bw, by+bh)

        self._draw_btn_min(nm, by, bw, bh, self._hover == 'min')
        self._draw_btn_max(mx, by, bw, bh, self._hover == 'max')
        self._draw_btn_close(cx, by, bw, bh, self._hover == 'close')

    def _draw_btn_bg(self, x, y, w, h, base_color, hover_color, is_hover):
        bg = hover_color if is_hover else base_color
        # Рисуем пиксельно-скругленную кнопку (3D эффект)
        self.create_rectangle(x+1, y, x+w-1, y+h, fill=bg, outline='white')
        self.create_rectangle(x, y+1, x+w, y+h-1, fill=bg, outline='white')
        self.create_rectangle(x+1, y+1, x+w-1, y+h-1, fill=bg, outline='#555555')

    def _draw_btn_min(self, x, y, w, h, hover):
        self._draw_btn_bg(x, y, w, h, XP_BTN_BLUE, XP_BTN_HOVER, hover)
        self.create_line(x+5, y+h-6, x+w-5, y+h-6, fill='white', width=2)

    def _draw_btn_max(self, x, y, w, h, hover):
        self._draw_btn_bg(x, y, w, h, XP_BTN_BLUE, XP_BTN_HOVER, hover)
        self.create_rectangle(x+5, y+5, x+w-5, y+h-5, outline='white', width=2)

    def _draw_btn_close(self, x, y, w, h, hover):
        self._draw_btn_bg(x, y, w, h, XP_CLOSE_BG, XP_CLOSE_HOVER, hover)
        self.create_line(x+6, y+6, x+w-6, y+h-6, fill='white', width=2)
        self.create_line(x+w-6, y+6, x+6, y+h-6, fill='white', width=2)

    def _hit(self, x, y):
        for name, (rx1, ry1, rx2, ry2) in self.btn_rects.items():
            if rx1 <= x <= rx2 and ry1 <= y <= ry2:
                return name
        return None

    def _set_hover(self, name):
        if self._hover != name:
            self._hover = name
            self._redraw()
            self.configure(cursor='hand2' if name else '')

    def _on_motion(self, e):
        self._set_hover(self._hit(e.x, e.y))

    def _on_press(self, e):
        if self._hit(e.x, e.y):
            self._dragging = False
            return
        self._dragging = True
        self._drag_ox = e.x_root - self.window.winfo_x()
        self._drag_oy = e.y_root - self.window.winfo_y()

    def _on_drag(self, e):
        if not self._dragging: return
        nx = e.x_root - self._drag_ox
        ny = e.y_root - self._drag_oy
        self.window.geometry(f'+{nx}+{ny}')

    def _on_release(self, e):
        hit = self._hit(e.x, e.y)
        if hit == 'min':
            self.window.minimize()
        elif hit == 'max':
            self.window.toggle_maximize()
        elif hit == 'close':
            self.window.destroy()


# ─────────────────────────── main app ───────────────────────────

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.overrideredirect(True)
        self.title("Windows 11 Key Manager - WKM 11")
        self.configure(fg_color=XP_BORDER_BLUE)  # Внешняя синяя рамка

        self.W, self.H = 820, 880
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f'{self.W}x{self.H}+{(sw - self.W) // 2}+{(sh - self.H) // 2}')
        self.resizable(False, False)

        self.log_queue = queue.Queue()
        self._is_maximized = False

        # ── Шапка ──
        self.titlebar = XPTitleBar(self, self, "Windows 11 Key Manager - WKM 11")
        self.titlebar.pack(side='top', fill='x')

        # ── Основной контейнер с рамкой ──
        # Используем tk.Frame для создания объемных рамок (3D эффект)
        self.outer_frame = tk.Frame(self, bg=XP_BORDER_BLUE, bd=3)
        self.outer_frame.pack(fill='both', expand=True, padx=0, pady=(0, 0))

        self.main_content = tk.Frame(
            self.outer_frame, bg=XP_BG, 
            highlightbackground='#FFFFFF', highlightcolor='#FFFFFF', highlightthickness=1
        )
        self.main_content.pack(fill='both', expand=True)

        # Статус-бар
        self.status = tk.Label(
            self.main_content, text='Готово', anchor='w',
            font=FONT_MAIN, bg=XP_BG, relief='sunken', bd=1, padx=6,
        )
        self.status.pack(side='bottom', fill='x')

        # Внутреннее содержимое
        self.inner = tk.Frame(self.main_content, bg=XP_BG, padx=12, pady=12)
        self.inner.pack(fill='both', expand=True)

        self._build_banner()
        self._build_admin_status()
        self._build_section1()
        self._build_section2()
        self._build_log()

        self.after(80, self._poll_queue)

    # ─────────── UI builders ───────────

    def _build_banner(self):
        header = tk.Canvas(self.inner, height=50, highlightthickness=0, bd=0, bg=XP_BG)
        header.pack(fill='x', pady=(0, 12))

        def draw(_=None):
            header.delete('all')
            w = header.winfo_width() or 780
            h = 50
            for i in range(h):
                t = i / h
                r = int(0x00 + (0x4A - 0x00) * t)
                g = int(0x54 + (0x9E - 0x54) * t)
                b = int(0xE3 + (0xFF - 0xE3) * t)
                header.create_line(0, i, w, i, fill=f'#{r:02x}{g:02x}{b:02x}')
            
            header.create_text(16, 25, text='Windows 11 Key Manager', anchor='w',
                               fill='#001A4D', font=('Tahoma', 16, 'bold'))
            header.create_text(15, 24, text='Windows 11 Key Manager', anchor='w',
                               fill='white', font=('Tahoma', 16, 'bold'))
            header.create_text(w - 16, 25, text='by @zxcxamazik', anchor='e',
                               fill='#CCE0FF', font=('Tahoma', 11, 'italic'))

        header.bind('<Configure>', draw)

    def _build_admin_status(self):
        self.admin_status = tk.Label(self.inner, text='', font=FONT_BOLD, bg=XP_BG, anchor='w')
        self.admin_status.pack(fill='x', pady=(0, 8))
        if is_admin():
            self.admin_status.config(text='✔  Права администратора получены', fg='#006600')
        else:
            self.admin_status.config(text='⚠  ВНИМАНИЕ: программа запущена без прав администратора!', fg='#CC0000')

    def _build_section1(self):
        g1 = XPGroupBox(self.inner, '1. Управление ключом')
        g1.pack(fill='x', pady=(0, 12))

        row = tk.Frame(g1.content, bg=XP_BG)
        row.pack(fill='x', padx=10, pady=10)

        XPButton(row, text='Очистка старого ключа', width=22, command=self.clear_key).pack(side='left', padx=(0, 10))
        XPButton(row, text='Восстановить хранилище лицензий', width=32, command=self.restore_store).pack(side='left', padx=(0, 10))
        XPButton(row, text='Ремонт системных файлов', width=24, command=self.repair_system).pack(side='left')

    def _build_section2(self):
        g2 = XPGroupBox(self.inner, '2. Установка ключа и активация (KMS)')
        g2.pack(fill='x', pady=(0, 12))
        body = g2.content

        # Редакция
        row1 = tk.Frame(body, bg=XP_BG)
        row1.pack(fill='x', padx=10, pady=(10, 4))
        tk.Label(row1, text='Редакция Windows 11:', font=FONT_MAIN, bg=XP_BG, anchor='w').pack(side='left')
        
        self.edition_var = tk.StringVar()
        self.edition_combo = ttk.Combobox(
            row1, textvariable=self.edition_var,
            values=[f'{n}  |  {k}' for n, k in GVLK_KEYS],
            state='readonly', width=55, font=FONT_MAIN
        )
        self.edition_combo.pack(side='left', padx=10, fill='x', expand=True)
        self.edition_combo.current(4)
        self.edition_combo.bind('<<ComboboxSelected>>', self.on_edition_change)

        # Ключ
        row2 = tk.Frame(body, bg=XP_BG)
        row2.pack(fill='x', padx=10, pady=4)
        tk.Label(row2, text='Ключ (GVLK):', font=FONT_MAIN, bg=XP_BG, anchor='w').pack(side='left')
        self.key_var = tk.StringVar(value=GVLK_KEYS[4][1])
        tk.Entry(row2, textvariable=self.key_var, font=('Courier New', 11), relief='sunken', bd=2).pack(side='left', padx=10, fill='x', expand=True, ipady=2)

        # KMS
        row3 = tk.Frame(body, bg=XP_BG)
        row3.pack(fill='x', padx=10, pady=4)
        tk.Label(row3, text='KMS сервер:', font=FONT_MAIN, bg=XP_BG, anchor='w').pack(side='left')
        self.kms_var = tk.StringVar(value='kms.loli.best')
        tk.Entry(row3, textvariable=self.kms_var, font=('Courier New', 11), relief='sunken', bd=2).pack(side='left', padx=10, fill='x', expand=True, ipady=2)

        # Кнопки действий
        row4 = tk.Frame(body, bg=XP_BG)
        row4.pack(fill='x', padx=10, pady=(10, 12))
        XPButton(row4, text='Установить ключ и активировать', width=32, command=self.install_and_activate).pack(side='left', padx=(0, 10))
        XPButton(row4, text='Показать информацию о лицензии', width=32, command=self.show_license).pack(side='left')

    def _build_log(self):
        g3 = XPGroupBox(self.inner, 'Лог выполнения')
        g3.pack(fill='both', expand=True)
        body = g3.content

        # Классический tk.Text + скроллбар для 100% XP стиля
        text_frame = tk.Frame(body, bg=XP_BG)
        text_frame.pack(fill='both', expand=True, padx=10, pady=(10, 10))

        scrollbar = tk.Scrollbar(text_frame, orient='vertical')
        scrollbar.pack(side='right', fill='y')

        self.log = tk.Text(
            text_frame, font=('Consolas', 10), bg='white', fg='black',
            relief='sunken', bd=2, wrap='word',
            yscrollcommand=scrollbar.set
        )
        self.log.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.log.yview)

        bottom = tk.Frame(body, bg=XP_BG)
        bottom.pack(fill='x', padx=10, pady=(0, 10))
        XPButton(bottom, text='Очистить лог', width=15, command=self.clear_log).pack(side='left')

    # ─────────── Window Management ───────────

    def toggle_maximize(self):
        """Развернуть/восстановить окно (работает как в Windows XP)."""
        if self._is_maximized:
            self.geometry(f'{self.W}x{self.H}')
            self._is_maximized = False
        else:
            sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
            self.geometry(f'{sw}x{sh}+0+0')
            self._is_maximized = True

    def minimize(self):
        self.overrideredirect(False)
        self.iconify()
        self.after(100, self._wait_restore)

    def _wait_restore(self):
        if self.state() == 'iconic':
            self.after(100, self._wait_restore)
        else:
            self.overrideredirect(True)

    # ─────────── queue / status ───────────

    def _poll_queue(self):
        try:
            while True:
                text = self.log_queue.get_nowait()
                self.log.insert('end', text + '\n')
                self.log.see('end')
        except queue.Empty:
            pass
        self.after(80, self._poll_queue)

    def append_log(self, text):
        self.log_queue.put(text)

    def set_status(self, text):
        self.after(0, lambda: self.status.config(text=text))

    def clear_log(self):
        self.log.delete('1.0', 'end')

    def on_edition_change(self, _=None):
        idx = self.edition_combo.current()
        if idx >= 0:
            self.key_var.set(GVLK_KEYS[idx][1])

    # ─────────── command runner ───────────

    def run_cmd(self, cmd, description):
        self.append_log(f'\n>>> {description}')
        self.append_log(f'$ {cmd}')
        try:
            proc = subprocess.Popen(
                cmd, shell=True,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding='cp866', errors='replace',
                bufsize=1, creationflags=subprocess.CREATE_NO_WINDOW,
            )
            for line in proc.stdout:
                self.append_log(line.rstrip())
            proc.wait()
            self.append_log(f'[Код возврата: {proc.returncode}]')
            return proc.returncode
        except Exception as e:
            self.append_log(f'ОШИБКА: {e}')
            return -1

    def run_async(self, func, status_text='Выполняется...'):
        def wrapper():
            self.set_status(status_text)
            try:
                func()
            except Exception as e:
                self.append_log(f'КРИТИЧЕСКАЯ ОШИБКА: {e}')
            finally:
                self.set_status('Готово')
        threading.Thread(target=wrapper, daemon=True).start()

    # ─────────── actions ───────────

    def clear_key(self):
        if not is_admin():
            messagebox.showerror('Ошибка', 'Требуются права администратора')
            return
        self.run_async(self._clear_key, 'Очистка старого ключа...')

    def _clear_key(self):
        slmgr = get_slmgr_path()
        self.append_log('\n════ ОЧИСТКА СТАРОГО КЛЮЧА ════')
        self.run_cmd(f'cscript //nologo "{slmgr}" /upk', 'Удаление ключа продукта (slmgr /upk)')
        self.run_cmd(f'cscript //nologo "{slmgr}" /cpky', 'Очистка ключа из реестра (slmgr /cpky)')
        self.append_log('════ ГОТОВО ════')

    def restore_store(self):
        if not is_admin():
            messagebox.showerror('Ошибка', 'Требуются права администратора')
            return
        if not messagebox.askyesno(
            'Подтверждение',
            'Будет переименован tokens.dat и переустановлены файлы лицензий.\n'
            'После завершения потребуется ПЕРЕЗАГРУЗКА ПК.\n\nПродолжить?'
        ):
            return
        self.run_async(self._restore_store, 'Восстановление хранилища...')

    def _restore_store(self):
        slmgr = get_slmgr_path()
        windir = os.environ.get('WINDIR', r'C:\Windows')
        tokens_dir = os.path.join(windir, 'System32', 'spp', 'store', '2.0')
        tokens = os.path.join(tokens_dir, 'tokens.dat')
        tokens_old = os.path.join(tokens_dir, 'tokens.old')

        self.append_log('\n════ ВОССТАНОВЛЕНИЕ ХРАНИЛИЩА ЛИЦЕНЗИЙ ════')
        self.run_cmd('net stop sppsvc', 'Остановка службы sppsvc')

        if os.path.exists(tokens_old):
            try:
                os.remove(tokens_old)
                self.append_log(f'Удалён старый файл: {tokens_old}')
            except Exception as e:
                self.append_log(f'Не удалось удалить tokens.old: {e}')

        if os.path.exists(tokens):
            self.run_cmd(f'ren "{tokens}" tokens.old', 'Переименование tokens.dat → tokens.old')
        else:
            self.append_log(f'Файл не найден, пропуск: {tokens}')

        self.run_cmd('net start sppsvc', 'Запуск службы sppsvc')
        self.run_cmd(f'cscript //nologo "{slmgr}" /rilc', 'Переустановка файлов лицензий (slmgr /rilc)')
        self.append_log('⚠  ВНИМАНИЕ: требуется ПЕРЕЗАГРУЗКА ПК!')
        self.append_log('════ ГОТОВО ════')

    def repair_system(self):
        if not is_admin():
            messagebox.showerror('Ошибка', 'Требуются права администратора')
            return
        if not messagebox.askyesno(
            'Подтверждение',
            'Ремонт системных файлов может занять 10–30 минут.\n'
            'Не закрывайте окно. Продолжить?'
        ):
            return
        self.run_async(self._repair_system, 'Ремонт системных файлов...')

    def _repair_system(self):
        self.append_log('\n════ РЕМОНТ СИСТЕМНЫХ ФАЙЛОВ ════')
        self.run_cmd('DISM /Online /Cleanup-Image /RestoreHealth', 'DISM: восстановление хранилища компонентов')
        self.run_cmd('sfc /scannow', 'SFC: проверка системных файлов')
        self.append_log('════ ГОТОВО ════')

    def install_and_activate(self):
        if not is_admin():
            messagebox.showerror('Ошибка', 'Требуются права администратора')
            return
        key = self.key_var.get().strip()
        kms = self.kms_var.get().strip()
        if not key or not kms:
            messagebox.showerror('Ошибка', 'Укажите ключ и KMS-сервер')
            return
        self.run_async(lambda: self._install_and_activate(key, kms), 'Установка ключа и активация...')

    def _install_and_activate(self, key, kms):
        slmgr = get_slmgr_path()
        self.append_log('\n════ УСТАНОВКА КЛЮЧА И АКТИВАЦИЯ ════')
        self.run_cmd(f'cscript //nologo "{slmgr}" /ipk {key}', 'Установка ключа (slmgr /ipk)')
        self.run_cmd(f'cscript //nologo "{slmgr}" /skms {kms}', 'Установка KMS-сервера (slmgr /skms)')
        self.run_cmd(f'cscript //nologo "{slmgr}" /ato', 'Активация онлайн (slmgr /ato)')
        self.run_cmd(f'cscript //nologo "{slmgr}" /dli', 'Информация о лицензии (slmgr /dli)')
        self.append_log('════ ГОТОВО ════')

    def show_license(self):
        self.run_async(self._show_license, 'Получение информации о лицензии...')

    def _show_license(self):
        slmgr = get_slmgr_path()
        self.append_log('\n════ ИНФОРМАЦИЯ О ЛИЦЕНЗИИ ════')
        self.run_cmd(f'cscript //nologo "{slmgr}" /dli', 'Текущая информация о лицензии')
        self.append_log('════ ГОТОВО ════')


# ─────────────────────────── entry point ───────────────────────────

def main():
    if not is_admin():
        MB_YESNO = 0x04
        MB_ICONQUESTION = 0x20
        IDYES = 6
        result = ctypes.windll.user32.MessageBoxW(
            0,
            'Для работы программы требуются права администратора.\n\n'
            'Перезапустить с повышенными правами?',
            'Windows Key Manager',
            MB_YESNO | MB_ICONQUESTION)
        if result == IDYES:
            script_args = ' '.join(f'"{a}"' for a in sys.argv)
            try:
                ctypes.windll.shell32.ShellExecuteW(
                    None, 'runas', sys.executable, script_args, None, 1)
            except Exception as e:
                print(f'Не удалось запросить права администратора: {e}')
        sys.exit()

    app = App()
    app.mainloop()


if __name__ == '__main__':
    main()