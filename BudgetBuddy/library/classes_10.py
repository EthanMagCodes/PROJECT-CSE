class Budget:
    def __init__(self, expense_type):
        self.expense_type = expense_type
        self.expenses_dict = {}  # Added so the dictionary exists when add_expenses runs

    def add_expenses(self):
        num_expenses = int(input(f"Enter the number of {self.expense_type} expenses you currently have: "))

        print("Enter input expenses in \"Type Cost\" format. For e.g., Milk 10:")
        for i in range(num_expenses):

            while True:
                try:
                    type, expense = input(f"Enter expense amount {i + 1}: ").split()
                    self.expenses_dict[type] = float(expense)
                    break
                except:
                    print("** ERROR **")
                    print("Wrong Input. Enter input expenses in \"Type Cost\" format. For e.g., Milk 10:")

        # Task 1b: Call write_to_file immediately once expenses are collected
        self.write_to_file()
        return self.get_expenses()

    def get_expenses(self):
        total_expenses = sum(self.expenses_dict.values())
        print(f"Total expenses for {self.expense_type}: ${total_expenses:.2f}")
        return total_expenses

    def get_expenses_list(self):
        print()
        print(f"Expenses for {self.expense_type} expenses are:")
        for type, expense in self.expenses_dict.items():
            print(f"{type}: ${expense}")

    def write_to_file(self):
        with open("expense_data.txt", "a") as data:
            data.write(f"{self.expense_type}\n")

            for type, expense in self.expenses_dict.items():
                data.write(f"{type} : ${expense}\n")
            data.write("\n")

    # ---------- Methods added for the GUI version ----------


    def add_expense(self, name, amount):
        """Add one expense. A repeated name adds to the existing amount."""
        name = name.strip().capitalize()      # so "milk" and " Milk" count as the same item
        if name == "":
            raise ValueError("Please enter a name for the expense.")
        if amount <= 0:
            raise ValueError("The amount must be greater than 0.")

        # Fixes the bug PyPal found where a duplicate name overwrote the earlier amount
        if name in self.expenses_dict:
            self.expenses_dict[name] += amount
        else:
            self.expenses_dict[name] = amount

    def remove_expense(self, name):
        """Delete one expense if it exists."""
        if name in self.expenses_dict:
            del self.expenses_dict[name]

    def get_total(self):
        """Return the category total (get_expenses() also prints it)."""
        return sum(self.expenses_dict.values())
