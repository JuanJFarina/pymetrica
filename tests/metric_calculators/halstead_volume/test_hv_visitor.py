import ast

import pytest

from pymetrica.metric_calculators.halstead_volume.hv_visitor import (
    HalsteadVolumeVisitor,
)


@pytest.mark.parametrize(
    ("expression", "operators"),
    [
        ("a and b and c", ["And", "And"]),
        ("a or b or c", ["Or", "Or"]),
        ("a and (b or c)", ["And", "Or"]),
    ],
)
def test_boolean_operators(expression: str, operators: list[str]) -> None:
    visitor = HalsteadVolumeVisitor()
    visitor.visit(ast.parse(expression))

    assert visitor.operators == operators
    assert visitor.operands == ["a", "b", "c"]
