import datetime
from decimal import Decimal

from app.calculation import Calculation
from app.calculator_memento import CalculatorMemento


def test_memento_to_dict_covers_return_line_34():
    history = [
        Calculation(operation="Addition", operand1=Decimal("2"), operand2=Decimal("3"))
    ]
    ts = datetime.datetime(2026, 2, 24, 12, 0, 0)

    m = CalculatorMemento(history=history, timestamp=ts)
    data = m.to_dict()

    assert data["timestamp"] == ts.isoformat()
    assert isinstance(data["history"], list)
    assert data["history"][0]["operation"] == "Addition"
    assert data["history"][0]["operand1"] == "2"
    assert data["history"][0]["operand2"] == "3"
    assert data["history"][0]["result"] == "5"


def test_memento_from_dict_covers_return_line_54():
    ts = datetime.datetime(2026, 2, 24, 12, 0, 0)
    data = {
        "timestamp": ts.isoformat(),
        "history": [
            {
                "operation": "Addition",
                "operand1": "2",
                "operand2": "3",
                "result": "5",
                "timestamp": ts.isoformat(),
            }
        ],
    }

    m = CalculatorMemento.from_dict(data)

    assert m.timestamp == ts
    assert len(m.history) == 1
    assert isinstance(m.history[0], Calculation)
    assert m.history[0].operation == "Addition"
    assert m.history[0].operand1 == Decimal("2")
    assert m.history[0].operand2 == Decimal("3")
    assert m.history[0].result == Decimal("5")