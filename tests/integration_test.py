import pytest
from src.data import DataProgram
from src.operations import Operations
from src.menu import Menu
from unittest.mock import patch


@pytest.fixture
def full_system():
    data = DataProgram()
    ops = Operations(data)
    menu = Menu(ops)
    return menu, ops, data


def test_full_credit_debit_flow(full_system):
    menu, ops, data = full_system

    # Initial balance check
    assert ops.view_balance() == 1000.00

    # Simulate credit of 100
    with patch("builtins.input", return_value="100"):
        menu.process_choice("2")
    assert ops.view_balance() == 1100.00

    # Simulate debit of 200
    with patch("builtins.input", return_value="200"):
        menu.process_choice("3")
    assert ops.view_balance() == 900.00

    # Try debit larger than balance -> insufficient funds
    with patch("builtins.input", return_value="2000"):
        menu.process_choice("3")
    assert ops.view_balance() == 900.00  # no change

    # Exit option
    result = menu.process_choice("4")
    assert result is False
