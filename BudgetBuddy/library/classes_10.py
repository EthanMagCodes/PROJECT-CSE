class Budget:
    def __init__(self, expense_type):
        self.expense_type = expense_type
        self.expenses_dict = {}

    def add_expense(self, name, amount):
        """Add one expense. A repeated name adds to the existing amount."""
        name = name.strip().capitalize()      # so "milk" and " Milk" count as the same item
        if name == "":
            raise ValueError("Please enter a name for the expense.")
        if amount <= 0:
            raise ValueError("The amount must be greater than 0.")

        # A duplicate name adds to the existing amount instead of overwriting it
        if name in self.expenses_dict:
            self.expenses_dict[name] += amount
        else:
            self.expenses_dict[name] = amount

    def remove_expense(self, name):
        """Delete one expense if it exists."""
        if name in self.expenses_dict:
            del self.expenses_dict[name]

    def get_total(self):
        """Return the total of all expenses in this category."""
        return sum(self.expenses_dict.values())
