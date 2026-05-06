"""
Expense Tracker - Трекер личных расходов
GUI-приложение на tkinter для отслеживания расходов
с фильтрацией, подсчётом суммы за период и сохранением в JSON.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
import json
import os

# --- Константы ---
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.json")
CATEGORIES = ["Еда", "Транспорт", "Развлечения", "Здоровье", "Одежда", "ЖКХ", "Связь", "Образование", "Другое"]
DATE_FORMAT = "%d.%m.%Y"


class ExpenseTracker:
    """Главный класс приложения Expense Tracker."""

    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker — Трекер расходов")
        self.root.geometry("900x650")
        self.root.minsize(800, 600)
        self.root.configure(bg="#f0f0f0")

        # Список всех расходов (каждый элемент — словарь)
        self.expenses = []

        # Загружаем данные из JSON при старте
        self.load_from_json()

        # Строим интерфейс
        self._build_input_frame()
        self._build_filter_frame()
        self._build_table_frame()
        self._build_summary_frame()

        # Заполняем таблицу данными
        self.refresh_table()

    # =========================================================================
    # Построение интерфейса
    # =========================================================================

    def _build_input_frame(self):
        """Фрейм ввода нового расхода."""
        frame = tk.LabelFrame(self.root, text="Добавить расход", padx=10, pady=10,
                              bg="#f0f0f0", font=("Arial", 11, "bold"))
        frame.pack(fill="x", padx=10, pady=(10, 5))

        # Сумма
        tk.Label(frame, text="Сумма (руб.):", bg="#f0f0f0", font=("Arial", 10)).grid(
            row=0, column=0, sticky="w", padx=5, pady=5)
        self.entry_amount = tk.Entry(frame, width=15, font=("Arial", 10))
        self.entry_amount.grid(row=0, column=1, padx=5, pady=5)

        # Категория
        tk.Label(frame, text="Категория:", bg="#f0f0f0", font=("Arial", 10)).grid(
            row=0, column=2, sticky="w", padx=5, pady=5)
        self.combo_category = ttk.Combobox(frame, values=CATEGORIES, state="readonly",
                                           width=15, font=("Arial", 10))
        self.combo_category.grid(row=0, column=3, padx=5, pady=5)
        self.combo_category.current(0)

        # Дата
        tk.Label(frame, text="Дата (ДД.ММ.ГГГГ):", bg="#f0f0f0", font=("Arial", 10)).grid(
            row=0, column=4, sticky="w", padx=5, pady=5)
        self.entry_date = tk.Entry(frame, width=15, font=("Arial", 10))
        self.entry_date.grid(row=0, column=5, padx=5, pady=5)
        # Подставляем сегодняшнюю дату по умолчанию
        self.entry_date.insert(0, date.today().strftime(DATE_FORMAT))

        # Кнопка «Добавить»
        btn_add = tk.Button(frame, text="Добавить расход", command=self.add_expense,
                            bg="#4CAF50", fg="white", font=("Arial", 10, "bold"),
                            padx=10, pady=3, cursor="hand2")
        btn_add.grid(row=0, column=6, padx=10, pady=5)

    def _build_filter_frame(self):
        """Фрейм фильтрации."""
        frame = tk.LabelFrame(self.root, text="Фильтрация и подсчёт", padx=10, pady=10,
                              bg="#f0f0f0", font=("Arial", 11, "bold"))
        frame.pack(fill="x", padx=10, pady=5)

        # Фильтр по категории
        tk.Label(frame, text="Категория:", bg="#f0f0f0", font=("Arial", 10)).grid(
            row=0, column=0, sticky="w", padx=5, pady=5)
        self.filter_category = ttk.Combobox(frame, values=["Все"] + CATEGORIES,
                                            state="readonly", width=15, font=("Arial", 10))
        self.filter_category.grid(row=0, column=1, padx=5, pady=5)
        self.filter_category.current(0)

        # Фильтр по дате «от»
        tk.Label(frame, text="Дата от:", bg="#f0f0f0", font=("Arial", 10)).grid(
            row=0, column=2, sticky="w", padx=5, pady=5)
        self.filter_date_from = tk.Entry(frame, width=12, font=("Arial", 10))
        self.filter_date_from.grid(row=0, column=3, padx=5, pady=5)

        # Фильтр по дате «до»
        tk.Label(frame, text="Дата до:", bg="#f0f0f0", font=("Arial", 10)).grid(
            row=0, column=4, sticky="w", padx=5, pady=5)
        self.filter_date_to = tk.Entry(frame, width=12, font=("Arial", 10))
        self.filter_date_to.grid(row=0, column=5, padx=5, pady=5)

        # Кнопка «Применить фильтр»
        btn_filter = tk.Button(frame, text="Применить", command=self.refresh_table,
                               bg="#2196F3", fg="white", font=("Arial", 10, "bold"),
                               padx=10, pady=3, cursor="hand2")
        btn_filter.grid(row=0, column=6, padx=5, pady=5)

        # Кнопка «Сбросить фильтр»
        btn_reset = tk.Button(frame, text="Сбросить", command=self.reset_filters,
                              bg="#FF9800", fg="white", font=("Arial", 10, "bold"),
                              padx=10, pady=3, cursor="hand2")
        btn_reset.grid(row=0, column=7, padx=5, pady=5)

        # Кнопка «Удалить выбранный»
        btn_delete = tk.Button(frame, text="Удалить", command=self.delete_expense,
                               bg="#f44336", fg="white", font=("Arial", 10, "bold"),
                               padx=10, pady=3, cursor="hand2")
        btn_delete.grid(row=0, column=8, padx=5, pady=5)

    def _build_table_frame(self):
        """Фрейм с таблицей расходов."""
        frame = tk.Frame(self.root, bg="#f0f0f0")
        frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Настройка столбцов таблицы
        columns = ("num", "date", "category", "amount")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=15)

        self.tree.heading("num", text="#")
        self.tree.heading("date", text="Дата")
        self.tree.heading("category", text="Категория")
        self.tree.heading("amount", text="Сумма (руб.)")

        self.tree.column("num", width=50, anchor="center")
        self.tree.column("date", width=120, anchor="center")
        self.tree.column("category", width=200, anchor="center")
        self.tree.column("amount", width=150, anchor="center")

        # Стиль для строк таблицы
        style = ttk.Style()
        style.configure("Treeview", font=("Arial", 10), rowheight=25)
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))

        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _build_summary_frame(self):
        """Фрейм с итоговой суммой."""
        frame = tk.Frame(self.root, bg="#f0f0f0")
        frame.pack(fill="x", padx=10, pady=(5, 10))

        self.label_total = tk.Label(frame, text="Итого: 0.00 руб.", bg="#f0f0f0",
                                    font=("Arial", 13, "bold"), fg="#333")
        self.label_total.pack(side="left", padx=10)

        self.label_count = tk.Label(frame, text="Записей: 0", bg="#f0f0f0",
                                     font=("Arial", 11), fg="#666")
        self.label_count.pack(side="left", padx=20)

        # Кнопка сохранения
        btn_save = tk.Button(frame, text="Сохранить в JSON", command=self.save_to_json,
                             bg="#607D8B", fg="white", font=("Arial", 10, "bold"),
                             padx=10, pady=3, cursor="hand2")
        btn_save.pack(side="right", padx=10)

    # =========================================================================
    # Логика приложения
    # =========================================================================

    def validate_amount(self, value):
        """Проверяет, что сумма — положительное число."""
        try:
            amount = float(value.replace(",", "."))
            if amount <= 0:
                return None
            return round(amount, 2)
        except ValueError:
            return None

    def validate_date(self, value):
        """Проверяет корректность даты в формате ДД.ММ.ГГГГ."""
        try:
            return datetime.strptime(value.strip(), DATE_FORMAT)
        except ValueError:
            return None

    def add_expense(self):
        """Добавляет новый расход в список."""
        # Валидация суммы
        amount = self.validate_amount(self.entry_amount.get().strip())
        if amount is None:
            messagebox.showerror("Ошибка", "Сумма должна быть положительным числом.\nПример: 150.50")
            self.entry_amount.focus_set()
            return

        # Валидация даты
        expense_date = self.validate_date(self.entry_date.get())
        if expense_date is None:
            messagebox.showerror("Ошибка", "Неверный формат даты.\nИспользуйте формат ДД.ММ.ГГГГ\nПример: 06.05.2026")
            self.entry_date.focus_set()
            return

        # Категория
        category = self.combo_category.get()
        if not category:
            messagebox.showerror("Ошибка", "Выберите категорию.")
            return

        # Добавляем запись
        expense = {
            "date": expense_date.strftime(DATE_FORMAT),
            "category": category,
            "amount": amount
        }
        self.expenses.append(expense)

        # Автосохранение в JSON
        self.save_to_json(silent=True)

        # Очищаем поле суммы для следующего ввода
        self.entry_amount.delete(0, tk.END)
        self.entry_amount.focus_set()

        # Обновляем таблицу
        self.refresh_table()

    def delete_expense(self):
        """Удаляет выбранный расход из списка."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись для удаления.")
            return

        if not messagebox.askyesno("Подтверждение", "Удалить выбранную запись?"):
            return

        # Получаем номер записи из первого столбца (нумерация с 1)
        item = self.tree.item(selected[0])
        values = item["values"]
        # Ищем запись в основном списке по дате, категории и сумме
        date_val = str(values[1])
        cat_val = str(values[2])
        amount_val = float(values[3])

        for i, exp in enumerate(self.expenses):
            if exp["date"] == date_val and exp["category"] == cat_val and exp["amount"] == amount_val:
                self.expenses.pop(i)
                break

        self.save_to_json(silent=True)
        self.refresh_table()

    def get_filtered_expenses(self):
        """Возвращает список расходов с учётом текущих фильтров."""
        filtered = self.expenses[:]

        # Фильтр по категории
        cat_filter = self.filter_category.get()
        if cat_filter and cat_filter != "Все":
            filtered = [e for e in filtered if e["category"] == cat_filter]

        # Фильтр по дате «от»
        date_from_str = self.filter_date_from.get().strip()
        if date_from_str:
            date_from = self.validate_date(date_from_str)
            if date_from:
                filtered = [e for e in filtered
                            if datetime.strptime(e["date"], DATE_FORMAT) >= date_from]
            else:
                messagebox.showwarning("Внимание",
                                       "Неверный формат даты «от».\nИспользуйте ДД.ММ.ГГГГ")

        # Фильтр по дате «до»
        date_to_str = self.filter_date_to.get().strip()
        if date_to_str:
            date_to = self.validate_date(date_to_str)
            if date_to:
                filtered = [e for e in filtered
                            if datetime.strptime(e["date"], DATE_FORMAT) <= date_to]
            else:
                messagebox.showwarning("Внимание",
                                       "Неверный формат даты «до».\nИспользуйте ДД.ММ.ГГГГ")

        return filtered

    def refresh_table(self):
        """Обновляет содержимое таблицы и итоговую сумму."""
        # Очищаем таблицу
        for row in self.tree.get_children():
            self.tree.delete(row)

        # Получаем отфильтрованные данные
        filtered = self.get_filtered_expenses()

        # Сортируем по дате (от новых к старым)
        filtered.sort(key=lambda e: datetime.strptime(e["date"], DATE_FORMAT), reverse=True)

        # Заполняем таблицу
        total = 0.0
        for i, exp in enumerate(filtered, start=1):
            self.tree.insert("", "end", values=(i, exp["date"], exp["category"], exp["amount"]))
            total += exp["amount"]

        # Обновляем итоговые показатели
        self.label_total.config(text=f"Итого: {total:,.2f} руб.".replace(",", " "))
        self.label_count.config(text=f"Записей: {len(filtered)}")

    def reset_filters(self):
        """Сбрасывает все фильтры."""
        self.filter_category.current(0)
        self.filter_date_from.delete(0, tk.END)
        self.filter_date_to.delete(0, tk.END)
        self.refresh_table()

    # =========================================================================
    # Работа с JSON
    # =========================================================================

    def save_to_json(self, silent=False):
        """Сохраняет все расходы в JSON-файл."""
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.expenses, f, ensure_ascii=False, indent=4)
            if not silent:
                messagebox.showinfo("Сохранено", f"Данные сохранены в:\n{DATA_FILE}")
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить данные:\n{e}")

    def load_from_json(self):
        """Загружает расходы из JSON-файла."""
        if not os.path.exists(DATA_FILE):
            self.expenses = []
            return
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                self.expenses = data
            else:
                self.expenses = []
        except (json.JSONDecodeError, Exception):
            self.expenses = []


# =========================================================================
# Точка входа
# =========================================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()
