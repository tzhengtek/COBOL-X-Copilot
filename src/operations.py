from .data import DataProgram

class Operations:
    def __init__(self, data: DataProgram):
        self.data_program = data

    def view_balance(self):
        return self.data_program.read()

    def process_credit(self, amount: float):
        balance = self.data_program.read()
        balance += abs(amount)
        self.data_program.write(balance)
        return balance

    def process_debit(self, amount: float):
        balance = self.data_program.read()
        if balance < amount:
            return None
        balance -= abs(amount)
        self.data_program.write(balance)
        return balance