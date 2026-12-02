import os
from BudgetBuddy.library.functions import calc_balance, financial_status
from library.classes_10 import Budget
user_name = input("Enter your name:")
os.system("cls" if os.name == "nt" else "clear")

print("Hey", user_name, "this is BudgetBuddy! Your personal Budgeting Assistant.")


user_income = int(input("Enter your monthly income:"))
grocery = Budget("Grocery")
car = Budget("Car")

exp_grocery = grocery.add_expenses()
exp_car = car.add_expenses()

total_all_expenses = []
total_all_expenses.append(exp_grocery)
total_all_expenses.append(exp_car)

balance = calc_balance(user_income, sum(total_all_expenses))
status = financial_status(balance)
print("Your balance is:", balance)
print("Your financial status is:", status)





    