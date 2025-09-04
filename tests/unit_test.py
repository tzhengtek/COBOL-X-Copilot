import pytest
from src.data import DataProgram
from src.operations import Operations
from src.menu import Menu
from unittest.mock import patch


# ---------- DataProgram Tests ----------
def test_data_program_initial_balance():
    dp = DataProgram()
    assert dp.read() == DataProgram.INITIAL_BALANCE


def test_data_program_write():
    dp = DataProgram()
    dp.write(500.0)
    assert dp.read() == 500.0


# ---------- Operations Tests ----------
@pytest.fixture
def operations():
    return Operations(DataProgram())

def test_view_balance(operations):
    assert operations.view_balance() == DataProgram.INITIAL_BALANCE

def test_process_credit(operations):
    new_balance = operations.process_credit(200.0)
    assert new_balance == DataProgram.INITIAL_BALANCE + 200.0

def test_process_debit_success(operations):
    new_balance = operations.process_debit(200.0)
    assert new_balance == DataProgram.INITIAL_BALANCE - 200.0

def test_process_debit_insufficient_funds(operations):
    result = operations.process_debit(2000.0)
    assert result is None


# ---------- Menu Tests ----------
@pytest.fixture
def menu(operations):
    return Menu(operations)

@patch("builtins.input", return_value="200")
def test_menu_credit_input(mock_input, menu):
    amount = menu._process_amount("credit")
    assert amount == 200.0

@patch("builtins.input", side_effect=ValueError)
def test_menu_credit_input_invalid(mock_input, menu):
    amount = menu._process_amount("credit")
    assert amount == 0.0
