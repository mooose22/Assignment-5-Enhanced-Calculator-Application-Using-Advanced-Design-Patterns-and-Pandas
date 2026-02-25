from unittest.mock import patch
import pytest
from app.calculator_repl import calculator_repl
from app.exceptions import ValidationError, OperationError
from decimal import Decimal



@patch("builtins.input", side_effect=["history", "exit"])
@patch("builtins.print")
def test_repl_history_prints(mock_print, mock_input):
    calculator_repl()
    assert any(
        "Calculation History" in str(c.args[0]) or "No calculations in history" in str(c.args[0])
        for c in mock_print.call_args_list
    )


@patch("builtins.input", side_effect=["undo", "redo", "exit"])
@patch("builtins.print")
def test_repl_undo_redo_empty(mock_print, mock_input):
    calculator_repl()
    mock_print.assert_any_call("Nothing to undo")
    mock_print.assert_any_call("Nothing to redo")


@patch("builtins.input", side_effect=["add", "cancel", "exit"])
@patch("builtins.print")
def test_repl_cancel_first_number(mock_print, mock_input):
    calculator_repl()
    mock_print.assert_any_call("Operation cancelled")


@patch("builtins.input", side_effect=["add", "2", "cancel", "exit"])
@patch("builtins.print")
def test_repl_cancel_second_number(mock_print, mock_input):
    calculator_repl()
    mock_print.assert_any_call("Operation cancelled")


@patch("builtins.input", side_effect=["blah", "exit"])
@patch("builtins.print")
def test_repl_unknown_command(mock_print, mock_input):
    calculator_repl()
    assert any("Unknown command" in str(c.args[0]) for c in mock_print.call_args_list)


@patch("builtins.input", side_effect=["save", "exit"])
@patch("builtins.print")
def test_repl_save_error(mock_print, mock_input):
    with patch("app.calculator.Calculator.save_history", side_effect=Exception("fail")):
        calculator_repl()
    assert any("Error saving history" in str(c.args[0]) for c in mock_print.call_args_list)


@patch("builtins.input", side_effect=["load", "exit"])
@patch("builtins.print")
def test_repl_load_error(mock_print, mock_input):
    with patch("app.calculator.Calculator.load_history", side_effect=Exception("fail")):
        calculator_repl()
    assert any("Error loading history" in str(c.args[0]) for c in mock_print.call_args_list)


@patch("builtins.input", side_effect=["exit"])
@patch("builtins.print")
def test_repl_exit_warning_when_save_fails(mock_print, mock_input):
    with patch("app.calculator.Calculator.save_history", side_effect=Exception("fail")):
        calculator_repl()
    assert any("Warning: Could not save history" in str(c.args[0]) for c in mock_print.call_args_list)


@patch("builtins.input", side_effect=["clear", "exit"])
@patch("builtins.print")
def test_repl_clear(mock_print, mock_input):
    with patch("app.calculator.Calculator.clear_history") as mock_clear:
        calculator_repl()
        mock_clear.assert_called_once()
    mock_print.assert_any_call("History cleared")


@patch("builtins.input", side_effect=["undo", "exit"])
@patch("builtins.print")
def test_repl_undo_success(mock_print, mock_input):
    with patch("app.calculator.Calculator.undo", return_value=True):
        calculator_repl()
    mock_print.assert_any_call("Operation undone")


@patch("builtins.input", side_effect=["redo", "exit"])
@patch("builtins.print")
def test_repl_redo_success(mock_print, mock_input):
    with patch("app.calculator.Calculator.redo", return_value=True):
        calculator_repl()
    mock_print.assert_any_call("Operation redone")


@patch("builtins.input", side_effect=["save", "exit"])
@patch("builtins.print")
def test_repl_save_success(mock_print, mock_input):
    with patch("app.calculator.Calculator.save_history") as mock_save:
        calculator_repl()
        mock_save.assert_called()
    assert any("History saved" in str(c.args[0]) for c in mock_print.call_args_list)


@patch("builtins.input", side_effect=["load", "exit"])
@patch("builtins.print")
def test_repl_load_success(mock_print, mock_input):
    with patch("app.calculator.Calculator.load_history") as mock_load:
        calculator_repl()
        assert mock_load.call_count >= 1

    assert any("History loaded" in str(c.args[0]) for c in mock_print.call_args_list)


@patch("builtins.input", side_effect=["add", "bad", "3", "exit"])
@patch("builtins.print")
def test_repl_validation_error_path(mock_print, mock_input):
    with patch("app.calculator.Calculator.perform_operation", side_effect=ValidationError("nope")):
        calculator_repl()
    assert any("Error:" in str(c.args[0]) for c in mock_print.call_args_list)


@patch("builtins.input", side_effect=["divide", "8", "0", "exit"])
@patch("builtins.print")
def test_repl_operation_error_path(mock_print, mock_input):
    with patch("app.calculator.Calculator.perform_operation", side_effect=OperationError("Division by zero")):
        calculator_repl()
    assert any("Error:" in str(c.args[0]) for c in mock_print.call_args_list)


def test_repl_ctrl_c(monkeypatch, capsys):
    calls = {"n": 0}

    def fake_input(_prompt):
        calls["n"] += 1
        if calls["n"] == 1:
            raise KeyboardInterrupt
        return "exit"

    monkeypatch.setattr("builtins.input", fake_input)
    calculator_repl()
    out = capsys.readouterr().out
    assert "Operation cancelled" in out


def test_repl_ctrl_d(monkeypatch, capsys):
    def fake_input(_prompt):
        raise EOFError

    monkeypatch.setattr("builtins.input", fake_input)
    calculator_repl()
    out = capsys.readouterr().out
    assert "Input terminated. Exiting" in out

@patch("builtins.input", side_effect=["exit"])
@patch("builtins.print")
def test_repl_exit_success_saves_history(mock_print, mock_input):
    with patch("app.calculator.Calculator.save_history", return_value=None):
        calculator_repl()

    mock_print.assert_any_call("History saved successfully.")
    mock_print.assert_any_call("Goodbye!")


@patch("builtins.input", side_effect=["add", "2", "3", "exit"])
@patch("builtins.print")
def test_repl_decimal_normalize_branch(mock_print, mock_input):
    with patch("app.calculator.Calculator.perform_operation", return_value=Decimal("5.000")):
        calculator_repl()

    assert any("\nResult: 5" in str(c.args[0]) for c in mock_print.call_args_list)


@patch("builtins.input", side_effect=["add", "2", "3", "exit"])
@patch("builtins.print")
def test_repl_unexpected_error_in_operation(mock_print, mock_input):
    with patch("app.calculator.Calculator.perform_operation", side_effect=Exception("boom")):
        calculator_repl()

    assert any("Unexpected error:" in str(c.args[0]) for c in mock_print.call_args_list)

@patch("builtins.input", side_effect=["exit"])
@patch("builtins.print")
def test_repl_exit_save_success_branch(mock_print, mock_input):
    with patch("app.calculator.Calculator.save_history", return_value=None):
        calculator_repl()

    mock_print.assert_any_call("History saved successfully.")
    mock_print.assert_any_call("Goodbye!")


@patch("builtins.input", side_effect=["add", "2", "3", "exit"])
@patch("builtins.print")
def test_repl_unexpected_error_branch(mock_print, mock_input):
    with patch("app.operations.OperationFactory.create_operation", side_effect=Exception("boom")):
        calculator_repl()

    assert any("Unexpected error:" in str(c.args[0]) for c in mock_print.call_args_list)


def test_repl_generic_error_in_loop(monkeypatch, capsys):
    calls = {"n": 0}

    def fake_input(_prompt):
        calls["n"] += 1
        if calls["n"] == 1:
            raise Exception("boom")
        return "exit"

    monkeypatch.setattr("builtins.input", fake_input)

    calculator_repl()
    out = capsys.readouterr().out
    assert "Error: boom" in out


def test_repl_fatal_error_on_startup():
    with patch("app.calculator_repl.Calculator", side_effect=Exception("init failed")):
        with pytest.raises(Exception):
            calculator_repl()

@patch("builtins.input", side_effect=["history", "exit"])
@patch("builtins.print")
def test_repl_history_empty_prints_message(mock_print, mock_input):
    with patch("app.calculator.Calculator.show_history", return_value=[]):
        calculator_repl()

    mock_print.assert_any_call("No calculations in history")