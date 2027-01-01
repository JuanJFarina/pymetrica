import ast

import pytest

from pymetrica.metric_calculators.primitive_obsession.po_visitor import POVisitor


@pytest.mark.parametrize(
    "annotation",
    ["list[typing.List[int]]", "dict[str, Mapping[int, str]]", "list[int] | Box[str]"],
)
def test_unsupported_nested_annotation_is_ignored(annotation: str) -> None:
    visitor = POVisitor()
    visitor.visit(ast.parse(f"value: {annotation}"))

    assert not visitor.all_primitives
    assert not visitor.targeted_primitives


def test_supported_nested_annotations_are_counted_once() -> None:
    visitor = POVisitor()
    visitor.visit(ast.parse("value: dict[str, list[int | float]] | str"))

    assert len(visitor.all_primitives) == 1
    assert visitor.targeted_primitives == visitor.all_primitives
