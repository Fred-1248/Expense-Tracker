import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

DATA_FILE = "expenses.json"


def load_expenses():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_expenses(expenses):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(expenses, f, ensure_ascii=False, indent=2)


class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker — Трекер расходов")
        self.root.resizable(False, False)

        self.expenses = load_expenses()

        self._build_input_frame()
        self._build_filter_frame()
        self._build_table()
        self._build_summary_frame()

        self.refresh_table()

    # ── Input form ──────────────────────────────────────────────────────────

    def _build_input_frame(self):
        frame = ttk.LabelFrame(self.root, text="Добавить расход", padding=10)
        frame.grid(row=0, column=0, padx=10, pady=8, sticky="ew")

        ttk.Label(frame, text="Сумма:").grid(row=0, column=0, sticky="w")
        self.amount_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.amount_var, width=15).grid(row=0, column=1, padx=5)

        ttk.Label(frame, text="Категория:").grid(row=0, column=2, sticky="w")
        self.category_var = tk.StringVar()
        categories = ["Еда", "Транспорт", "Развлечения", "Здоровье", "Одежда", "Другое"]
        ttk.Combobox(frame, textvariable=self.category_var, values=categories, width=15,
                     state="readonly").grid(row=0, column=3, padx=5)
        self.category_var.set(categories[0])

        ttk.Label(frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=4, sticky="w")
        self.date_var = tk.StringVar(value=datetime.today().strftime("%Y-%m-%d"))
        ttk.Entry(frame, textvariable=self.date_var, width=14).grid(row=0, column=5, padx=5)

        ttk.Button(frame, text="Добавить расход", command=self.add_expense).grid(
            row=0, column=6, padx=10)

    # ── Filter form ─────────────────────────────────────────────────────────

    def _build_filter_frame(self):
        frame = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        frame.grid(row=1, column=0, padx=10, pady=4, sticky="ew")

        ttk.Label(frame, text="Категория:").grid(row=0, column=0, sticky="w")
        self.filter_cat_var = tk.StringVar(value="Все")
        categories = ["Все", "Еда", "Транспорт", "Развлечения", "Здоровье", "Одежда", "Другое"]
        ttk.Combobox(frame, textvariable=self.filter_cat_var, values=categories, width=15,
                     state="readonly").grid(row=0, column=1, padx=5)

        ttk.Label(frame, text="Дата с:").grid(row=0, column=2, sticky="w")
        self.filter_from_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.filter_from_var, width=14).grid(row=0, column=3, padx=5)

        ttk.Label(frame, text="Дата по:").grid(row=0, column=4, sticky="w")
        self.filter_to_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.filter_to_var, width=14).grid(row=0, column=5, padx=5)

        ttk.Button(frame, text="Применить фильтр", command=self.refresh_table).grid(
            row=0, column=6, padx=5)
        ttk.Button(frame, text="Сбросить", command=self.reset_filters).grid(
            row=0, column=7, padx=5)

    # ── Table ────────────────────────────────────────────────────────────────

    def _build_table(self):
        frame = ttk.Frame(self.root)
        frame.grid(row=2, column=0, padx=10, pady=4, sticky="nsew")

        columns = ("id", "amount", "category", "date")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=14)

        self.tree.heading("id", text="№")
        self.tree.heading("amount", text="Сумма (₽)")
        self.tree.heading("category", text="Категория")
        self.tree.heading("date", text="Дата")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("amount", width=110, anchor="e")
        self.tree.column("category", width=140, anchor="center")
        self.tree.column("date", width=110, anchor="center")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        ttk.Button(self.root, text="Удалить выбранное", command=self.delete_selected).grid(
            row=3, column=0, pady=4)

    # ── Summary ──────────────────────────────────────────────────────────────

    def _build_summary_frame(self):
        frame = ttk.Frame(self.root)
        frame.grid(row=4, column=0, padx=10, pady=6, sticky="ew")

        ttk.Label(frame, text="Итого по фильтру:").grid(row=0, column=0, sticky="w")
        self.total_var = tk.StringVar(value="0.00 ₽")
        ttk.Label(frame, textvariable=self.total_var, font=("Arial", 11, "bold")).grid(
            row=0, column=1, padx=10)

    # ── Logic ────────────────────────────────────────────────────────────────

    def validate_amount(self, value: str) -> float:
        """Raises ValueError if amount is invalid."""
        value = value.strip().replace(",", ".")
        amount = float(value)
        if amount <= 0:
            raise ValueError("Сумма должна быть положительным числом.")
        return amount

    def validate_date(self, value: str) -> str:
        """Raises ValueError if date format is wrong."""
        value = value.strip()
        datetime.strptime(value, "%Y-%m-%d")
        return value

    def add_expense(self):
        # Validate amount
        try:
            amount = self.validate_amount(self.amount_var.get())
        except ValueError as e:
            messagebox.showerror("Ошибка", f"Некорректная сумма: {e}\nВведите положительное число.")
            return

        # Validate date
        try:
            date = self.validate_date(self.date_var.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректная дата.\nФормат: ГГГГ-ММ-ДД (например, 2026-05-01)")
            return

        category = self.category_var.get().strip()
        if not category:
            messagebox.showerror("Ошибка", "Выберите категорию.")
            return

        expense = {
            "amount": round(amount, 2),
            "category": category,
            "date": date,
        }
        self.expenses.append(expense)
        save_expenses(self.expenses)

        self.amount_var.set("")
        self.date_var.set(datetime.today().strftime("%Y-%m-%d"))
        self.refresh_table()

    def get_filtered(self):
        cat_filter = self.filter_cat_var.get()
        from_str = self.filter_from_var.get().strip()
        to_str = self.filter_to_var.get().strip()

        from_date = None
        to_date = None

        if from_str:
            try:
                from_date = datetime.strptime(from_str, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Ошибка", "Некорректная дата «с».\nФормат: ГГГГ-ММ-ДД")
                return None

        if to_str:
            try:
                to_date = datetime.strptime(to_str, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Ошибка", "Некорректная дата «по».\nФормат: ГГГГ-ММ-ДД")
                return None

        result = []
        for exp in self.expenses:
            if cat_filter != "Все" and exp["category"] != cat_filter:
                continue
            exp_date = datetime.strptime(exp["date"], "%Y-%m-%d")
            if from_date and exp_date < from_date:
                continue
            if to_date and exp_date > to_date:
                continue
            result.append(exp)

        return result

    def refresh_table(self):
        filtered = self.get_filtered()
        if filtered is None:
            return

        for row in self.tree.get_children():
            self.tree.delete(row)

        total = 0.0
        for i, exp in enumerate(filtered, start=1):
            self.tree.insert("", "end", values=(i, f"{exp['amount']:.2f}", exp["category"], exp["date"]))
            total += exp["amount"]

        self.total_var.set(f"{total:.2f} ₽")

    def reset_filters(self):
        self.filter_cat_var.set("Все")
        self.filter_from_var.set("")
        self.filter_to_var.set("")
        self.refresh_table()

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Удаление", "Выберите строку для удаления.")
            return

        filtered = self.get_filtered()
        if filtered is None:
            return

        indices_to_delete = set()
        for item in selected:
            row_num = int(self.tree.item(item, "values")[0]) - 1
            exp = filtered[row_num]
            # Find actual index in self.expenses
            for idx, e in enumerate(self.expenses):
                if e is exp:
                    indices_to_delete.add(idx)
                    break

        self.expenses = [e for i, e in enumerate(self.expenses) if i not in indices_to_delete]
        save_expenses(self.expenses)
        self.refresh_table()


def main():
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()


if __name__ == "__main__":
    main()
