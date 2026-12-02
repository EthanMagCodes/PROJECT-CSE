from library.classes_10 import Budget



def save_budget(filename, income, goal, budgets):
    # "w" replaces the whole file each time, so categories never repeat
    with open(filename, "w") as file:
        file.write(f"Income : ${income}\n")
        file.write(f"Savings Goal : ${goal}\n\n")

        for category, budget in budgets.items():
            if len(budget.expenses_dict) > 0:      # skip empty categories
                file.write(f"{category}\n")
                for name, amount in budget.expenses_dict.items():
                    file.write(f"{name} : ${amount}\n")
                file.write("\n")


def load_budget(filename):
    income = 0.0
    goal = 0.0
    budgets = {}
    current_budget = None      # the category we are reading right now

    with open(filename, "r") as file:
        for line in file:
            line = line.strip()

            if line == "":
                current_budget = None              # blank line = end of category
            elif line.startswith("Income : $"):
                income = float(line.split("$")[1])
            elif line.startswith("Savings Goal : $"):
                goal = float(line.split("$")[1])
            elif " : $" in line and current_budget is not None:
                name, amount = line.split(" : $")  # "Milk : $25.0" -> "Milk", "25.0"
                current_budget.add_expense(name, float(amount))
            else:
                current_budget = Budget(line)      # any other line is a category name
                budgets[line] = current_budget

    return income, goal, budgets
