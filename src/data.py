class DataProgram:
    INITIAL_BALANCE = 1000.00

    def __init__(self):
        self.storage_balance = self.INITIAL_BALANCE

    def read(self):
        return self.storage_balance

    def write(self, balance):
        self.storage_balance = balance
        return self.storage_balance