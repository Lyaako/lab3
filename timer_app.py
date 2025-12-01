"""
Лабораторная работа №3
Вариант 13: Таймер-секундомер

Реализовано:
- Полностью независимые секундомер и таймер
- Активный отсчёт продолжается в фоне при переключении режимов
- Точные временные вычисления (без ускорения)
- Отдельные кнопки переключения под дисплеем
- Ввод времени: часы / минуты / секунды
- После сброса таймера — можно задать новое время
- Меню, обработка исключений, изменяемый размер окна
- Соответствие PEP 8
"""

import tkinter as tk
from tkinter import messagebox, Menu, Toplevel, Label, Entry, Button
import time


class TimeInputDialog:
    """Модальное окно для ввода часов, минут и секунд."""
    def __init__(self, parent):
        self.top = Toplevel(parent)
        self.top.title("Установить таймер")
        self.top.geometry("300x150")
        self.top.resizable(False, False)
        self.top.grab_set()
        self.result = None

        Label(self.top, text="Часы:").grid(row=0, column=0, padx=10, pady=5, sticky='e')
        self.hours_entry = Entry(self.top, width=10)
        self.hours_entry.grid(row=0, column=1, padx=10, pady=5)
        self.hours_entry.insert(0, "0")

        Label(self.top, text="Минуты:").grid(row=1, column=0, padx=10, pady=5, sticky='e')
        self.minutes_entry = Entry(self.top, width=10)
        self.minutes_entry.grid(row=1, column=1, padx=10, pady=5)
        self.minutes_entry.insert(0, "1")

        Label(self.top, text="Секунды:").grid(row=2, column=0, padx=10, pady=5, sticky='e')
        self.seconds_entry = Entry(self.top, width=10)
        self.seconds_entry.grid(row=2, column=1, padx=10, pady=5)
        self.seconds_entry.insert(0, "0")

        button_frame = tk.Frame(self.top)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)

        Button(button_frame, text="ОК", width=10, command=self.ok).pack(side='left', padx=5)
        Button(button_frame, text="Отмена", width=10, command=self.cancel).pack(side='left', padx=5)

        self.top.bind("<Return>", lambda event: self.ok())
        self.top.bind("<Escape>", lambda event: self.cancel())

    def ok(self):
        try:
            h = int(self.hours_entry.get() or 0)
            m = int(self.minutes_entry.get() or 0)
            s = int(self.seconds_entry.get() or 0)
            if h < 0 or m < 0 or s < 0:
                raise ValueError("Значения не могут быть отрицательными")
            if h == 0 and m == 0 and s == 0:
                raise ValueError("Введите хотя бы одно ненулевое значение")
            total_seconds = h * 3600 + m * 60 + s
            if total_seconds > 24 * 3600:
                raise ValueError("Максимальное время — 24 часа")
            self.result = total_seconds
            self.top.destroy()
        except ValueError as e:
            messagebox.showerror("Ошибка", f"Некорректный ввод:\n{e}")

    def cancel(self):
        self.result = None
        self.top.destroy()


class TimerApp:

    def toggle_start_stop(self):
        """Переключает между запуском и остановкой в зависимости от текущего состояния."""
        if self.view_mode == "stopwatch":
            if self.sw_running:
                self.stop_current()
            else:
                self.start_current()
        else:  # timer
            if self.tm_running:
                self.stop_current()
            else:
                self.start_current()

    def copy_current_time(self):
        """Копирует текущее отображаемое время в буфер обмена."""
        current_time = self.time_label.cget("text")
        self.root.clipboard_clear()
        self.root.clipboard_append(current_time)
        messagebox.showinfo("Скопировано", f"Время скопировано: {current_time}")

    def show_shortcuts(self):
        """Показывает список горячих клавиш."""
        shortcuts = (
            "Горячие клавиши:\n"
            "Пробел — Старт/Пауза"
        )
        messagebox.showinfo("Горячие клавиши", shortcuts)

    def __init__(self, root):
        self.root = root
        self.root.title("Таймер-секундомер")
        self.root.geometry("420x260")
        self.root.resizable(True, True)

        # === Секундомер ===
        self.sw_running = False
        self.sw_elapsed = 0.0  # накопленное время

        # === Таймер ===
        self.tm_running = False
        self.tm_end_time = 0.0  # момент окончания таймера
        self.tm_target = 0      # исходное время (сек)
        self.tm_remaining = 0   # оставшееся время (для паузы и отображения)

        # === Отображаемый режим ===
        self.view_mode = "stopwatch"  # "stopwatch" или "timer"

        self.create_menu()

        # Дисплей времени
        self.time_label = tk.Label(root, text="00:00:00", font=("Helvetica", 32))
        self.time_label.pack(pady=10)

        # Кнопки управления
        control_frame = tk.Frame(root)
        control_frame.pack(pady=5)

        self.start_btn = tk.Button(control_frame, text="Старт", width=10, command=self.start_current)
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = tk.Button(control_frame, text="Стоп", width=10, command=self.stop_current)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        self.reset_btn = tk.Button(control_frame, text="Сброс", width=10, command=self.reset_current)
        self.reset_btn.pack(side=tk.LEFT, padx=5)

        # Кнопки переключения режима
        mode_frame = tk.Frame(root)
        mode_frame.pack(pady=10)

        self.sw_button = tk.Button(mode_frame, text="Секундомер", width=15, command=self.view_stopwatch)
        self.sw_button.pack(side=tk.LEFT, padx=5)

        self.tm_button = tk.Button(mode_frame, text="Таймер", width=15, command=self.view_timer)
        self.tm_button.pack(side=tk.LEFT, padx=5)

        # Запуск фонового обновления
        self.update_background()

        # Горячие клавиши
        self.root.bind('<space>', lambda e: self.toggle_start_stop())
 


    def create_menu(self):
        menubar = Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = Menu(menubar, tearoff=0)
        file_menu.add_command(label="Выход", command=self.root.quit)
        menubar.add_cascade(label="Файл", menu=file_menu)

        actions_menu = Menu(menubar, tearoff=0)
        actions_menu.add_command(label="Старт", command=self.start_current, accelerator="Space")
        actions_menu.add_command(label="Стоп", command=self.stop_current)
        actions_menu.add_command(label="Сброс", command=self.reset_current, accelerator="Ctrl+R")
        actions_menu.add_separator()
        actions_menu.add_command(label="Режим: Секундомер", command=self.view_stopwatch)
        actions_menu.add_command(label="Режим: Таймер", command=self.view_timer)
        menubar.add_cascade(label="Действия", menu=actions_menu)

        edit_menu = Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Копировать текущее время", command=self.copy_current_time)
        menubar.add_cascade(label="Правка", menu=edit_menu)

        help_menu = Menu(menubar, tearoff=0)
        help_menu.add_command(label="Горячие клавиши", command=self.show_shortcuts)
        help_menu.add_command(label="О программе", command=self.show_about)
        menubar.add_cascade(label="Справка", menu=help_menu)


    def view_stopwatch(self):
        self.view_mode = "stopwatch"
        self.update_display()

    def view_timer(self):
        if self.tm_target == 0:
            dialog = TimeInputDialog(self.root)
            self.root.wait_window(dialog.top)
            if dialog.result is not None:
                self.tm_target = dialog.result
                self.tm_remaining = self.tm_target
        self.view_mode = "timer"
        self.update_display()

    def start_current(self):
        if self.view_mode == "stopwatch":
            if not self.sw_running:
                self.sw_running = True
                self.sw_session_start = time.time() - self.sw_elapsed
        else:  # timer
            if self.tm_target == 0:
                self.view_timer()
                return
            if not self.tm_running and self.tm_remaining > 0:
                self.tm_running = True
                self.tm_end_time = time.time() + self.tm_remaining

    def stop_current(self):
        if self.view_mode == "stopwatch":
            if self.sw_running:
                self.sw_running = False
                # Накапливаем время
        else:
            if self.tm_running:
                self.tm_running = False
                # Сохраняем оставшееся время
                self.tm_remaining = max(0, self.tm_end_time - time.time())

    def reset_current(self):
        if self.view_mode == "stopwatch":
            self.sw_running = False
            self.sw_elapsed = 0.0
        else:
            self.tm_running = False
            self.tm_target = 0
            self.tm_remaining = 0
            # Предложить новое время
            dialog = TimeInputDialog(self.root)
            self.root.wait_window(dialog.top)
            if dialog.result is not None:
                self.tm_target = dialog.result
                self.tm_remaining = self.tm_target
        self.update_display()

    def update_background(self):
        """Обновление обоих режимов каждые 100 мс."""
        # Обновляем секундомер
        if self.sw_running:
            self.sw_elapsed = time.time() - (self.sw_start_time_offset if hasattr(self, 'sw_start_time_offset') else 0)
            # Но лучше: используем разность от последней паузы
            # Однако проще пересчитывать относительно начала сессии
            # → В нашем случае мы не храним start_time, а просто накапливаем
            # → Это требует хранения момента запуска — исправим:

        # Исправленный подход: храним момент запуска секундомера
        #if not hasattr(self, 'sw_session_start'):
            #self.sw_session_start = time.time() - self.sw_elapsed

        if self.sw_running:
            self.sw_elapsed = time.time() - self.sw_session_start

        # Обновляем таймер
        if self.tm_running:
            remaining = self.tm_end_time - time.time()
            if remaining <= 0:
                self.tm_running = False
                self.tm_remaining = 0
                self.tm_target = 0
                messagebox.showinfo("Таймер", "Время вышло!")
            else:
                self.tm_remaining = remaining

        self.update_display()
        self.root.after(100, self.update_background)

    def update_display(self):
        if self.view_mode == "stopwatch":
            total = int(self.sw_elapsed)
        else:
            total = int(self.tm_remaining)
        h = total // 3600
        m = (total % 3600) // 60
        s = total % 60
        self.time_label.config(text=f"{h:02}:{m:02}:{s:02}")

    def show_about(self):
        messagebox.showinfo(
            "О программе",
            "Таймер-секундомер\n"
            "Лабораторная работа №3\n"
            "Вариант 13\n"
            "Студент: Аграновская А. С\n"
            "Группа: ИДБ-24-13\n"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = TimerApp(root)
    root.mainloop()