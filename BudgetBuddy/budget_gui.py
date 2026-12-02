
#BudgetBuddy - Final Project Part B (GUI)
#CSE 1010, Fall 2026


import os
import math
import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from library.classes_10 import Budget
from BudgetBuddy.library.functions import calc_balance, financial_status
from BudgetBuddy.library.file_manager import save_budget, load_budget

# =====================================================================
# SETTINGS
# =====================================================================
DATA_FILE = "budget_data.txt"
CATEGORIES = ["Grocery", "Car", "Housing", "Bills", "Fun", "Other"]

# Color theme
BG = "#EEF2F7"
CARD = "#FFFFFF"
PURPLE = "#4F46E5"
GREEN = "#16A34A"
RED = "#DC2626"
ORANGE = "#F59E0B"
GRAY = "#6B7280"

# Fixed color per category so the pie chart stays consistent between updates
CATEGORY_COLORS = {"Grocery": "#22C55E", "Car": "#3B82F6", "Housing": "#A855F7",
                   "Bills": "#F97316", "Fun": "#EC4899", "Other": "#14B8A6"}

FONT = "Segoe UI"

# =====================================================================
# DATA
# budgets maps each category name to a Budget object, and each Budget
# stores its own expenses in expenses_dict ({item name: amount}).
# =====================================================================
income = 0.0
goal = 0.0
budgets = {}
for name in CATEGORIES:
    budgets[name] = Budget(name)


# =====================================================================
# BUTTON FUNCTIONS
# Each one validates input, updates the data, then calls refresh().
# =====================================================================
def set_income():
    """Read and validate the monthly income."""
    global income
    try:
        new_income = float(income_entry.get())
        if new_income < 0:
            raise ValueError        # treat negatives the same as non-numeric input
    except ValueError:
        messagebox.showerror("Invalid income", "Please enter a positive number, like 2500 or 2500.50")
        return
    income = new_income
    refresh()


def set_goal():
    """Read and validate the savings goal."""
    global goal
    try:
        new_goal = float(goal_entry.get())
        if new_goal <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Invalid goal", "Please enter a goal greater than 0, like 1000")
        return
    goal = new_goal
    refresh()


def add_expense():
    """Add the entered expense to the selected category."""
    category = category_box.get()
    item = item_entry.get()
    try:
        amount = float(amount_entry.get())
    except ValueError:
        messagebox.showerror("Invalid amount", "Please enter a number for the amount, like 12.50")
        return

    # Budget.add_expense raises ValueError for a blank name or a non-positive amount
    try:
        budgets[category].add_expense(item, amount)
    except ValueError as error:
        messagebox.showerror("Invalid expense", str(error))
        return

    item_entry.delete(0, tk.END)
    amount_entry.delete(0, tk.END)
    refresh()


def delete_expense():
    """Remove the selected row(s) from the data."""
    selected = table.selection()
    if len(selected) == 0:
        messagebox.showinfo("Nothing selected", "Click an expense in the list first, then press Delete.")
        return
    for row in selected:
        category, item, amount = table.item(row, "values")
        budgets[category].remove_expense(item)
    refresh()


def save_file():
    """Write the current budget to DATA_FILE."""
    save_budget(DATA_FILE, income, goal, budgets)
    messagebox.showinfo("Saved", f"Your budget was saved to:\n{os.path.abspath(DATA_FILE)}")


def load_file():
    """Replace the current budget with the one saved in DATA_FILE."""
    global income, goal
    try:
        loaded_income, loaded_goal, loaded_budgets = load_budget(DATA_FILE)
    except FileNotFoundError:
        messagebox.showinfo("No saved file", "There is no saved budget yet. Add some expenses and click Save first.")
        return
    except ValueError:
        messagebox.showerror("Load failed", "The save file is not in the right format.")
        return

    income = loaded_income
    goal = loaded_goal

    # Reset every category first so categories missing from the file end up empty
    budgets.clear()
    for name in CATEGORIES:
        budgets[name] = Budget(name)
    for name in loaded_budgets:
        budgets[name] = loaded_budgets[name]

    income_entry.delete(0, tk.END)
    income_entry.insert(0, str(income))
    goal_entry.delete(0, tk.END)
    if goal > 0:
        goal_entry.insert(0, str(goal))

    refresh()
    messagebox.showinfo("Loaded", "Your saved budget was loaded.")


# =====================================================================
# DISPLAY
# refresh() rebuilds the whole display from the data after every change,
# so the table, totals and charts always match what is stored.
# =====================================================================
def refresh():
    """Redraw the table, summary, extras and charts."""
    # Expense table
    for row in table.get_children():
        table.delete(row)
    for category, budget in budgets.items():
        for item, amount in budget.expenses_dict.items():
            table.insert("", tk.END, values=(category, item, f"${amount:,.2f}"))

    # Totals, using calc_balance() and financial_status() from functions.py
    total_expenses = 0
    for budget in budgets.values():
        total_expenses += budget.get_total()
    balance = calc_balance(income, total_expenses)
    status = financial_status(balance)

    if balance > 0:
        color = GREEN
    elif balance < 0:
        color = RED
    else:
        color = ORANGE

    if balance < 0:
        balance_text = f"-${-balance:,.2f}"     # format as -$50.00 rather than $-50.00
    else:
        balance_text = f"${balance:,.2f}"

    income_label.config(text=f"Income:  ${income:,.2f}")
    expenses_label.config(text=f"Expenses:  ${total_expenses:,.2f}")
    balance_label.config(text=f"Balance:  {balance_text}", fg=color)
    status_label.config(text=status, fg=color)

    draw_budget_bar(total_expenses)
    show_biggest_category()
    show_goal_progress(balance)
    draw_charts(total_expenses)


def draw_budget_bar(total_expenses):
    """Extra feature: progress bar showing the share of income spent."""
    # Guard against dividing by zero, since income starts at 0
    if income > 0:
        percent = total_expenses / income * 100
    elif total_expenses > 0:
        percent = 100
    else:
        percent = 0

    if percent < 75:
        bar_color = GREEN
    elif percent <= 100:
        bar_color = ORANGE
    else:
        bar_color = RED

    budget_bar.delete("all")
    bar_width = min(percent, 100) / 100 * BAR_WIDTH     # cap the bar at full width when overspending
    budget_bar.create_rectangle(0, 0, bar_width, BAR_HEIGHT, fill=bar_color, outline="")
    percent_label.config(text=f"Budget used: {percent:.0f}% of your income is spent")


def show_biggest_category():
    """Extra feature: show the category with the highest total."""
    biggest_category = ""
    biggest_amount = 0
    for category, budget in budgets.items():
        if budget.get_total() > biggest_amount:
            biggest_amount = budget.get_total()
            biggest_category = category

    if biggest_category == "":
        tip_label.config(text="Tip: add expenses to see where your money goes.")
    else:
        tip_label.config(text=f"Tip: you spend the most on {biggest_category} (${biggest_amount:,.2f}).")


def show_goal_progress(balance):
    """Extra feature: estimate the months needed to reach the savings goal."""
    if goal <= 0:
        goal_label.config(text="Enter a goal to see how long it will take to save for it.", fg=GRAY)
    elif balance <= 0:
        goal_label.config(text="You aren't saving anything yet. Spend less than you earn to reach your goal.", fg=RED)
    else:
        months = math.ceil(goal / balance)      # round up, since a partial month still has to be waited out
        if months == 1:
            goal_label.config(text=f"You'll reach your ${goal:,.2f} goal in 1 month!", fg=GREEN)
        else:
            goal_label.config(text=f"Saving ${balance:,.2f} a month, you'll reach your "
                                   f"${goal:,.2f} goal in {months} months.", fg=GREEN)


def show_percent(percent):
    """Pie chart label: hide percentages on slices too small to fit them."""
    if percent >= 6:
        return f"{percent:.0f}%"
    return ""


def draw_charts(total_expenses):
    """Draw the income vs. expenses bar chart and the spending pie chart."""
    bar_chart.clear()
    pie_chart.clear()

    bars = bar_chart.bar(["Income", "Expenses"], [income, total_expenses], color=[GREEN, RED], width=0.5)
    bar_chart.bar_label(bars, fmt="$%.0f")
    bar_chart.set_title("Income vs Expenses", fontweight="bold")

    bar_chart.margins(y=0.2)        # headroom for the bar labels

    # Only include categories that have expenses
    labels = []
    sizes = []
    colors = []
    for category, budget in budgets.items():
        if budget.get_total() > 0:
            labels.append(category)
            sizes.append(budget.get_total())
            colors.append(CATEGORY_COLORS.get(category, GRAY))

    if len(sizes) > 0:
        pie_chart.pie(sizes, colors=colors, autopct=show_percent, startangle=90,
                      textprops={"color": "white", "fontweight": "bold"})
        # Legend beside the pie so small slices don't have overlapping labels
        pie_chart.legend(labels, loc="center left", bbox_to_anchor=(1, 0.5), frameon=False)
    else:
        pie_chart.text(0.5, 0.5, "No expenses yet", ha="center", va="center", color=GRAY)
        pie_chart.axis("off")
    pie_chart.set_title("Spending by Category", fontweight="bold")

    figure.tight_layout()
    canvas.draw()


# =====================================================================
# STYLE HELPERS
# =====================================================================
def make_card(parent, title):
    """Return a titled white panel."""
    card = tk.Frame(parent, bg=CARD, padx=15, pady=8, relief="groove", bd=2)
    tk.Label(card, text=title, bg=CARD, font=(FONT, 13, "bold")).pack(anchor="w", pady=(0, 4))
    return card


def make_button(parent, text, color, command):
    """Return a flat, colored button that runs command when clicked."""
    return tk.Button(parent, text=text, command=command, bg=color, fg="white",
                     font=(FONT, 10, "bold"), relief="flat", padx=12, pady=5, cursor="hand2")


# =====================================================================
# WINDOW LAYOUT
# Left column: inputs, numbered in the order a user fills them in.
# Right column: expense table and charts.
# =====================================================================
gui = tk.Tk()
gui.title("BudgetBuddy")
gui.geometry("1920x1080")
gui.configure(bg=BG)

# Header
header = tk.Frame(gui, bg=PURPLE, pady=8)
header.pack(fill="x")
tk.Label(header, text="BudgetBuddy", bg=PURPLE, fg="white", font=(FONT, 22, "bold")).pack()
tk.Label(header, text="Your personal budgeting assistant", bg=PURPLE, fg="white", font=(FONT, 11)).pack()

# Columns
left = tk.Frame(gui, bg=BG)
left.pack(side="left", fill="y", padx=15, pady=12)
right = tk.Frame(gui, bg=BG)
right.pack(side="left", fill="both", expand=True, padx=(0, 15), pady=12)

# 1. Income
income_card = make_card(left, "1. Monthly Income ($)")
income_card.pack(fill="x", pady=(0, 10))
income_entry = tk.Entry(income_card, font=(FONT, 11), width=15)
income_entry.pack(side="left", padx=(0, 8))
make_button(income_card, "Set Income", PURPLE, set_income).pack(side="left")

# 2. Add an expense
expense_card = make_card(left, "2. Add an Expense")
expense_card.pack(fill="x", pady=(0, 10))

tk.Label(expense_card, text="Category", bg=CARD, font=(FONT, 10)).pack(anchor="w")
category_box = ttk.Combobox(expense_card, values=CATEGORIES, state="readonly", font=(FONT, 11))
category_box.current(0)
category_box.pack(fill="x", pady=(0, 5))

tk.Label(expense_card, text="Item (e.g. Milk, Gas, Rent)", bg=CARD, font=(FONT, 10)).pack(anchor="w")
item_entry = tk.Entry(expense_card, font=(FONT, 11))
item_entry.pack(fill="x", pady=(0, 5))

tk.Label(expense_card, text="Amount ($)", bg=CARD, font=(FONT, 10)).pack(anchor="w")
amount_row = tk.Frame(expense_card, bg=CARD)
amount_row.pack(fill="x")
amount_entry = tk.Entry(amount_row, font=(FONT, 11), width=12)
amount_entry.pack(side="left", padx=(0, 8))
make_button(amount_row, "+ Add Expense", GREEN, add_expense).pack(side="left", fill="x", expand=True)

# 3. Savings goal (extra feature)
goal_card = make_card(left, "3. Savings Goal ($)")
goal_card.pack(fill="x", pady=(0, 10))
goal_row = tk.Frame(goal_card, bg=CARD)
goal_row.pack(fill="x")
goal_entry = tk.Entry(goal_row, font=(FONT, 11), width=15)
goal_entry.pack(side="left", padx=(0, 8))
make_button(goal_row, "Set Goal", PURPLE, set_goal).pack(side="left")
goal_label = tk.Label(goal_card, text="", bg=CARD, font=(FONT, 10), wraplength=260, justify="left")
goal_label.pack(anchor="w", pady=(6, 0))

# Summary
summary_card = make_card(left, "Summary")
summary_card.pack(fill="x")
income_label = tk.Label(summary_card, text="", bg=CARD, font=(FONT, 11))
income_label.pack(anchor="w")
expenses_label = tk.Label(summary_card, text="", bg=CARD, font=(FONT, 11))
expenses_label.pack(anchor="w")
balance_label = tk.Label(summary_card, text="", bg=CARD, font=(FONT, 14, "bold"))
balance_label.pack(anchor="w")
status_label = tk.Label(summary_card, text="", bg=CARD, font=(FONT, 11, "bold"))
status_label.pack(anchor="w", pady=(0, 4))

# Budget-used bar (extra feature): a colored rectangle drawn on a gray canvas
BAR_WIDTH = 260
BAR_HEIGHT = 18
budget_bar = tk.Canvas(summary_card, width=BAR_WIDTH, height=BAR_HEIGHT, bg="#E5E7EB", highlightthickness=0)
budget_bar.pack(anchor="w")
percent_label = tk.Label(summary_card, text="", bg=CARD, fg=GRAY, font=(FONT, 9))
percent_label.pack(anchor="w")

# Expense table
table_card = make_card(right, "Your Expenses")
table_card.pack(fill="both", expand=True, pady=(0, 10))

table = ttk.Treeview(table_card, columns=("category", "item", "amount"), show="headings", height=7)
table.heading("category", text="Category")
table.heading("item", text="Item")
table.heading("amount", text="Amount")
table.column("amount", anchor="e")
table.pack(fill="both", expand=True)

tip_label = tk.Label(table_card, text="", bg=CARD, fg=PURPLE, font=(FONT, 10, "italic"))
tip_label.pack(anchor="w", pady=(6, 0))

table_buttons = tk.Frame(table_card, bg=CARD)
table_buttons.pack(fill="x", pady=(6, 0))
make_button(table_buttons, "Delete Selected", RED, delete_expense).pack(side="left")
make_button(table_buttons, "Load from File", GRAY, load_file).pack(side="right")
make_button(table_buttons, "Save to File", PURPLE, save_file).pack(side="right", padx=8)

# Charts: FigureCanvasTkAgg embeds the matplotlib figure as a tkinter widget
chart_card = make_card(right, "Charts")
chart_card.pack(fill="both", expand=True)

figure = Figure(figsize=(7, 2.8), dpi=100)
bar_chart = figure.add_subplot(1, 2, 1)
pie_chart = figure.add_subplot(1, 2, 2)
canvas = FigureCanvasTkAgg(figure, master=chart_card)
canvas.get_tk_widget().pack(fill="both", expand=True)

# Start the app
refresh()
gui.mainloop()
