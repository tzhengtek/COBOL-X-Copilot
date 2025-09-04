from .operations import Operations

class Menu:
    def __init__(self, operations: Operations):
        self.operations = operations

    def display(self):
        print("--------------------------------")
        print("Account Management System")
        print("1. View Balance")
        print("2. Credit Account")
        print("3. Debit Account")
        print("4. Exit")
        print("--------------------------------")

    def _process_amount(self, choice: str):
        try:
            return float(input(f"Enter {choice} amount: "))
        except ValueError:
            return 0.0

    def process_choice(self, choice: str):
        match choice[0]:
            case '1':
                balance = self.operations.view_balance()
                print(f"Current balance: {balance:09.2f}")
            case '2':
                amount = self._process_amount("credit")
                result = self.operations.process_credit(amount)
                print(f"Amount credited. New balance: {result:09.2f}")
            case '3':
                amount = self._process_amount("debit")
                result = self.operations.process_debit(amount)
                if result is None:
                    print("Insufficient funds for this debit.")
                else:
                    print(f"Amount debited. New balance: {result:09.2f}")
            case '4':
                return False
            case _:
                print("Invalid choice, please select 1-4.")
        return True
